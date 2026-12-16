"""
Course: CSE 351, week 10
File: functions.py
Author: Hannah Crenshaw

Instructions:

Depth First Search
https://www.youtube.com/watch?v=9RHO6jU--GU

Breadth First Search
https://www.youtube.com/watch?v=86g8jAQug04


Requesting a family from the server:
family_id = 6128784944
data = get_data_from_server('{TOP_API_URL}/family/{family_id}')

Example JSON returned from the server
{
    'id': 6128784944, 
    'husband_id': 2367673859,        # use with the Person API
    'wife_id': 2373686152,           # use with the Person API
    'children': [2380738417, 2185423094, 2192483455]    # use with the Person API
}

Requesting an individual from the server:
person_id = 2373686152
data = get_data_from_server('{TOP_API_URL}/person/{person_id}')

Example JSON returned from the server
{
    'id': 2373686152, 
    'name': 'Stella', 
    'birth': '9-3-1846', 
    'parent_id': 5428641880,   # use with the Family API
    'family_id': 6128784944    # use with the Family API
}


--------------------------------------------------------------------------------------
You will lose 10% if you don't detail your part 1 and part 2 code below

Describe how to speed up part 1

Right now, each thread has to wait for processing to take place before the next
layer of threads can start. I would impliment a queue instead of recursion
to allow the next threads to start faster instead of the threads doubling
at each level. 
I could speed up part 1 by adding items to a queue and having a pool of threads process
them instead of having each function create, run and join threads in specific sections. 
Right now, some parts of the code are still waiting on each other. 


Describe how to speed up part 2

MORE THREADS (:<
Split into threaded functions that request data and threaded functions that process
data. Currently, a single thread has to wait multiple times to continue and in order to
add the next families to the queue. A producer-consumer pattern would allow for a more
fair split in work and let lots of threads just wait while a few threads put things
in the tree.


Extra (Optional) 10% Bonus to speed up part 3

I would seperate some of the tasks into different functions and have multiple
queues between them. Hopefully, this would allow some processes to continue
taking place while a thread is waiting for a response. For example, a thread
could work on requesting more data or putting data in a tree while the server
is waiting to respond. Right now, it's still quite syncronous. 

"""
from common import *
import threading
import queue

# -----------------------------------------------------------------------------
def depth_fs_pedigree(family_id, tree):
    # KEEP this function even if you don't implement it
    # TODO - implement Depth first retrieval
    # TODO - Printing out people and families that are retrieved from the server will help debugging

    # 1. Get family ID data
    # 2. Create Family and add to tree if doesn't exist
    # 3. For each child, add child if doesn't exist
    # 4. For each parent: 
    #   a. Check if the parent exists. 
    #   b. Add parent to tree if don't exist
    #   c. Run parent's family recursively using this function 
    #   d. NOTE: Do we need to run family ID if parent is already in tree? No? I don't think so?
    # 5. Only return once all child functions/threads have returned/joined


    # Get family data
    data = get_data_from_server(f'{TOP_API_URL}/family/{family_id}')

    if not isinstance(data, dict):
        return
    husband_id = data.get('husband_id', None)
    wife_id = data.get('wife_id', None)
    children_id_list = data.get('children', [])

    # Add family
    family = Family(data)
    tree.add_family(family)

    # Add children
    for child_id in children_id_list:
        add_person_to_tree(child_id, tree)

    # Add spouse, traverse parents' lines (Threads, Recursion)
    parent_threads = []
    for spouse_id in [husband_id, wife_id]:
        if spouse_id is not None:
            # the add_person_to_tree returns data to prevent double calling for parent_id
            spouse_data = add_person_to_tree(spouse_id, tree)

            if spouse_data is not None:
                spouse_family_id = spouse_data['parent_id']
                new_thread = threading.Thread(target=depth_fs_pedigree, args=(spouse_family_id, tree))
                parent_threads.append(new_thread)

    # Run threads
    for thread in parent_threads:
        thread.start()
    for thread in parent_threads:
        thread.join()



# -----------------------------------------------------------------------------
def breadth_fs_pedigree(family_id, tree):
    # KEEP this function even if you don't implement it
    # TODO - implement breadth first retrieval
    # TODO - Printing out people and families that are retrieved from the server will help debugging

    NUM_THREADS = 20
    # IDEAS:
    # How do I add and call from a queue? 
    # Maybe use a helper function? 
    # 1. Grab family information
    # 2. Process family information
    # 3. Add two parent ID's to queue. 
    # 4. Run again with next item in queue

    # What I need: Threads, processor function, que

    family_que = queue.Queue()
    family_que.put(family_id)

    threads = []
    for i in range(NUM_THREADS):
        threads.append(threading.Thread(target=process_bfs, args=(family_que, tree)))
    for thread in threads:
        thread.start()

    family_que.join() # Only proceeds when all tasks are done :D

    for i in range(NUM_THREADS):
        family_que.put("All Done!")

    for thread in threads:
        thread.join()

    



# -----------------------------------------------------------------------------
def breadth_fs_pedigree_limit5(family_id, tree):
    # KEEP this function even if you don't implement it
    # TODO - implement breadth first retrieval
    #      - Limit number of concurrent connections to the FS server to 5
    # TODO - Printing out people and families that are retrieved from the server will help debugging

    NUM_THREADS = 5

    # What I need: Threads, processor function, que

    family_que = queue.Queue()
    family_que.put(family_id)

    threads = []
    for i in range(NUM_THREADS):
        threads.append(threading.Thread(target=process_bfs, args=(family_que, tree)))
    for thread in threads:
        thread.start()

    family_que.join() 

    for i in range(NUM_THREADS):
        family_que.put("All Done!")

    for thread in threads:
        thread.join()

# -----------------------------------------------------------------------------
# Helper Functions for me <3

def add_person_to_tree(person_id, tree):
    if not tree.does_person_exist(person_id):
        person_data = get_data_from_server(f'{TOP_API_URL}/person/{person_id}')
        person_object = Person(person_data)
        tree.add_person(person_object)
        return person_data

def add_person_data(person_data, tree):
    # This function takes person data instead of id to reduce server calls 
    if not tree.does_person_exist(person_data['id']):
        # DEBUG
        person_object = Person(person_data)
        tree.add_person(person_object)
        return person_data


def process_bfs(family_que, tree):
    # Grab family information from family_que
    # Add next families to queue
    # Process family details and add to family

    while True: # because this is a threaded function
        family_id = family_que.get()
        if family_id == "All Done!":
            return
        else:
            family_data = get_data_from_server(f'{TOP_API_URL}/family/{family_id}')
            if not isinstance(family_data, dict):
                family_que.task_done()
                continue

            # Queue next family immediately for speed :D
            if family_data.get('wife_id', None) is not None:
                wife_data = get_data_from_server(f'{TOP_API_URL}/person/{family_data['wife_id']}')
                family_que.put(wife_data['parent_id'])
            if family_data.get('husband_id', None) is not None:
                husband_data = get_data_from_server(f'{TOP_API_URL}/person/{family_data['husband_id']}')
                family_que.put(husband_data['parent_id'])

            # Add family and people to tree
            add_person_data(wife_data, tree)
            add_person_data(husband_data, tree)

            for child_id in family_data.get('children', []):
                child_data = get_data_from_server(f'{TOP_API_URL}/person/{child_id}')
                add_person_data(child_data, tree)

            tree.add_family(Family(family_data))

            # Say that we are done with this node
            family_que.task_done()


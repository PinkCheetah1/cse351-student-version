"""
Course: CSE 351, week 10
File: functions.py
Author: <your name>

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

I could speed up part 1 by adding items to a queue and having a pool of threads process
them instead of having each function create, run and join threads in specific sections. 
Right now, some parts of the code are still waiting on each other. 


Describe how to speed up part 2

<Add your comments here>


Extra (Optional) 10% Bonus to speed up part 3

<Add your comments here>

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
    # TODO: Distinguish between server response error and end of family tree
    # DEBUG
    print(data)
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

    pass

# -----------------------------------------------------------------------------
def breadth_fs_pedigree_limit5(family_id, tree):
    # KEEP this function even if you don't implement it
    # TODO - implement breadth first retrieval
    #      - Limit number of concurrent connections to the FS server to 5
    # TODO - Printing out people and families that are retrieved from the server will help debugging

    pass

# -----------------------------------------------------------------------------
# Helper Functions for me <3

def add_person_to_tree(person_id, tree):
    if not tree.does_person_exist(person_id):
        # DEBUG 
        print(f'Adding {person_id} to tree')
        person_data = get_data_from_server(f'{TOP_API_URL}/person/{person_id}')
        person_object = Person(person_data)
        tree.add_person(person_object)
        return person_data
    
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

<Add your comments here>


Describe how to speed up part 2

<Add your comments here>


Extra (Optional) 10% Bonus to speed up part 3

<Add your comments here>

"""
from common import *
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
    # 6. TODO: Handle server being busy (?)

    # Get family data
    data = get_data_from_server(f'{TOP_API_URL}/family/{family_id}')
    # TODO: Distinguish between server response error and end of family tree
    if not isinstance(data, dict):
        return
    husband_id = data.get('husband_id', None)
    wife_id = data.get('wife_id', None)
    children_id_list = data.get('children', [])

    family = Family(data)
    # TODO check if family exists
    tree.add_family(family)
    # Add each child to family tree, if they don't exist
    for child_id in children_id_list:
        # TODO Check to see if child person exists
        # Create Person with person data
        child_data = get_data_from_server(f'{TOP_API_URL}/person/{child_id}')
        child_person = Person(child_data)
        tree.add_person(child_person)

    # TODO Check if husband and wife persons exist in tree
    # Add each spouse to tree and run recursively to find their parents
    for spouse_id in [husband_id, wife_id]:
        if spouse_id is not None:
            spouse_data = get_data_from_server(f'{TOP_API_URL}/person/{spouse_id}')
            spouse_person = Person(spouse_data)
            tree.add_person(spouse_person)

            parent_family_id = spouse_data['parent_id']
            depth_fs_pedigree(parent_family_id, tree)





    

    pass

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
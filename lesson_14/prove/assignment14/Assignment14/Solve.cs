using System.Collections.Concurrent;
using Newtonsoft.Json.Linq;

namespace Assignment14;

public static class Solve
{
    private static readonly HttpClient HttpClient = new()
    {
        Timeout = TimeSpan.FromSeconds(180)
    };
    public const string TopApiUrl = "http://127.0.0.1:8123";

    // This function retrieves JSON from the server
    public static async Task<JObject?> GetDataFromServerAsync(string url)
    {
        try
        {
            var jsonString = await HttpClient.GetStringAsync(url);
            return JObject.Parse(jsonString); // This is the RETURNED OBJECT
        }
        catch (HttpRequestException e)
        {
            Console.WriteLine($"Error fetching data from {url}: {e.Message}");
            return null;
        }
    }

    // This function takes in a person ID and retrieves a Person object
    // Hint: It can be used in a "new List<Task<Person?>>()" list
    private static async Task<Person?> FetchPersonAsync(long personId)
    {
        var personJson = await Solve.GetDataFromServerAsync($"{Solve.TopApiUrl}/person/{personId}");
        return personJson != null ? Person.FromJson(personJson.ToString()) : null;
    }

    // This function takes in a family ID and retrieves a Family object
    // Hint: It can be used in a "new List<Task<Family?>>()" list
    private static async Task<Family?> FetchFamilyAsync(long familyId)
    {
        var familyJson = await Solve.GetDataFromServerAsync($"{Solve.TopApiUrl}/family/{familyId}");
        return familyJson != null ? Family.FromJson(familyJson.ToString()) : null;
    }
    
    // =======================================================================================================
    public static async Task<bool> DepthFS(long familyId, Tree tree)
    {
        // Note: invalid IDs are zero not null

        // TODO - add you solution here
        // STEPS: 
        // 1. Get family data from family ID
        // 2. If not the right kind of object: return
        // 3. Add Family
        // 4. Get Husband, Wife, and Children IDs
        // 5. Add Children
        // 6. Add Parents to tree, as long as Parents' IDs are not 0
        // 7. Traverse Parents' family IDs 
        // 8. Wait for all threads above to finish
        // 9. Uh... return True????
        
        // 1. Get family data with family ID
        if (familyId == 0) return true; // return immediately if invalid family ID (0)
        Family? familyObj = await FetchFamilyAsync(familyId);
        List<Task> treeAddTasks = new List<Task>();
        
        // 2. Make sure data is there. If not, return. 
        if (familyObj == null) return true; // If null, return immediately
        
        // 3. Add Family to tree
        Task familyTask = Task.Run(() => tree.AddFamily(familyObj));
        treeAddTasks.Add(familyTask); // This is for awaiting later
        
        // 4. Get Husband, Wife, and Children IDs
        long husbandId = familyObj.HusbandId;
        long wifeId = familyObj.WifeId;
        List<long> childrenIds = familyObj.Children;
        
        // 5. Add Children to Tree using IDs in childrenIds
        foreach (long childId in childrenIds)
        {
            Task childTask = Task.Run(async () =>
            {
                Person? childObj = await FetchPersonAsync(childId);
                if (childObj != null)
                {
                    if (!tree.DoesPersonExist(childId))
                    {
                        tree.AddPerson(childObj);
                    }
                }
            });
            treeAddTasks.Add(childTask);
        }
        
        // 6. Add Parents to tree (Check parent ID values)
        // 7. Traverse Parent's Lines
        long[] parentIds = new []{ wifeId, husbandId };
        foreach (long parentId in parentIds)
        {
            Task parentTask = Task.Run(async () =>
            {
                Person? parentObj = await FetchPersonAsync(parentId);
                if (parentObj != null)
                {
                    if (!tree.DoesPersonExist(parentId))
                    {
                        tree.AddPerson(parentObj);
                        // Traverse Parent line
                        await DepthFS(parentObj.ParentId, tree);
                    }
                }
            });
            treeAddTasks.Add(parentTask);
        }
        
        // 8. Wait for all tasks to finish before returning
        Task.WaitAll(treeAddTasks.ToArray());
        return true;
    }

    // =======================================================================================================
    public static async Task<bool> BreadthFS(long famid, Tree tree)
    {
        // Note: invalid IDs are zero not null
        // TODO - add you solution here
        
        // 1. Create Queue
        // 2. Create Worker Tasks to process info
        // Worker tasks will:
        //      a. Get family id from queue
        //      b. Double check validity of family ID
        //      c. Add parents to tree
        //      d. Queue Parent Ids
        //      e. Add children to tree
        //      f. Close when no more tasks?
        // 3. Somehow close once queue is empty? Signal workers somehow?
        // 4. Wait for workers to return
        // 5. Return
        
        if (famid == 0) return true; // return immediately if invalid family ID (0)
        Family? familyObj = await FetchFamilyAsync(famid);
        List<Task> treeAddTasks = new List<Task>();
        
        if (familyObj == null) return true; // If null, return immediately
        
        return true;
    }
}

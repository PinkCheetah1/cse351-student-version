using System.Collections.Concurrent;
using System.Diagnostics;

namespace assignment11;

public class Assignment11
{
    private const long START_NUMBER = 10_000_000_000;
    private const int RANGE_COUNT = 1_000_000;
    
    private static int numbersProcessed = 0;
    private static int primeCount = 0;
    private const int NUM_THREADS = 10;
        
    // Queue for numbers
    private static ConcurrentQueue<long> numQue = new ConcurrentQueue<long>();

    private static void IsPrime()
    {
        bool numIsPrime;
        while (!numQue.IsEmpty)
        {
            numIsPrime = true;
            if (numQue.TryDequeue(out long n))
            {
                if (n is <= 3 and > 1)
                {
                    numIsPrime = false;
                }
                if (n % 2 == 0 || n % 3 == 0) numIsPrime = false;

                for (long i = 5; i * i <= n; i = i + 6)
                {
                    if (n % i == 0 || n % (i + 2) == 0)
                        numIsPrime = false;
                }
                
                if (numIsPrime) Interlocked.Increment(ref primeCount);
                Interlocked.Increment(ref numbersProcessed);
            }
            else
            {
                Thread.Sleep(10);
            }
        }
    }

    public static void Main(string[] args)
    {
        
        // Load the Queue
        for (long i = START_NUMBER; i < START_NUMBER + RANGE_COUNT; i++)
        {
            numQue.Enqueue(i);
        }
        
        Console.WriteLine("Prime numbers found:");

        var stopwatch = Stopwatch.StartNew();
        
        // Create my threads
        List<Thread> threadList = new List<Thread>();
        for (int i = 1; i <= NUM_THREADS; i++)
        {
            int id = i;
            Thread newThread = new Thread(IsPrime);
            threadList.Add(newThread);
            
            newThread.Start();
        }


        foreach (Thread t in threadList)
        {
            t.Join();
        }
        stopwatch.Stop();

        Console.WriteLine(); // New line after all primes are printed
        Console.WriteLine();

        // Should find 43427 primes for range_count = 1000000
        Console.WriteLine($"Numbers processed = {numbersProcessed}");
        Console.WriteLine($"Primes found      = {primeCount}");
        Console.WriteLine($"Total time        = {stopwatch.Elapsed}");        
    }
}
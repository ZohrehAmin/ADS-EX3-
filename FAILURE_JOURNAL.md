Act1 : Compare chained hash table vs linear-probing table 
   * F1:
      * Prediction : For load factor = 0.5, it is expected to run both hash-tables in O(1). We start by tow arrays with length 2000 for 1000 datas.
      * observation :
          Results in figures and tables shown in act1/results and act1/figures confirm the prediction. 
             1.For all n in linear probing the average number of probes remained  in the scope of 2.2 up to 2.2, and for chained hash table it remained in the scope of 1.35 up to 1.36.
            2. Maximum probes for linear probing hash table caused by longest cluster increased sharply from 25 for n= 1000 to 180 for 1000000. In chained hash table it slowly boosted from 3 for n=1000 to 7 for n=1000000. This difference is because of dependency of table's entries in linear probing hash table while since there is no dependency between table's entries in chained hash table, maximum probes did not increase sharply.
      * Gaps: the only gap between prediction and results was for the precise slope in graph of linear probing hash table.
      * Why:In linear probing due to clustering phenomenon, as a cluster grows larger, the probability that a new key will collide with it and that two    adjacent clusters will merge increases.consequently, an unlucky entry pays a much heavier penalty compared to chained hash table.
      * How to overcome: Firstly, I recommend to use independent hash tables such as chained hash tables. Secondly, determind the table size dinamically.
         As soon as the ratio of occupied entries to the table size exceeds a predetermined threshold, resize the table.

   *F2:
      * Prediction F2: As load factor increases from 0.5 to 0.99, it is expected for linear-probing table to generate a heavy cluster and probe a data like linear search, and for chained hash table it is predicted to build buckets with more than one element, however probing a data will be done in O(1).     
      * Observation: As alpha grows the slop increases untill the alpha reaches 0.9 the lorgest cluster suddenly expanded to hundreds of entries.
      * Gaps: It was expected that the decline of performance is gradual but the threshol of total failure emerged suddenly and explosively.
      * Why: As mentioned in previous section, while clusters grows thee probability of collision for next data increases,thus the probability of merging adjacent clusters boosts exponentially.
      * How to overcome: If we insist on using linear hash table it would be useful to Rehash and resize the table before the exploding threshold. The threshold can be between 0.7 to 0.85 (less than 0.9) .


Act2 :
   *F3a:
      *Prediction: In the case two functions (h1 and h2) are not independent, it is predicted that the performance do not increase, because they do not support prevention from collisions because  in the case of collision they produce same keys again. We just have twice as much space compared to the single hash function. To be more precise the largest chain will be expected to be as half length.

      * Observation:At alpha = 1.0 (m=1000), the maximum load for independent d=2 was 3. When I set the correlation to rho = 0.9, the maximum load doubled to 6. When the two hash functions were completely identical (h1=h2), the maximum load reached 7, which behaves just like the single-choice baseline (d=1).

      * Gap: As i mention in prediction section , I expected that independent hash functions will not affect the performance significantly. So, there is no gap between my prediction and obtained results and even identical hashes completely destroyed the “Power of Two Choices” effect.

      * Reasons:The algorithm needs the second bucket candidate to be independent to provide new choices. When h2 is correlated with or identical to h1 both choices point to the exact same or neighboring buckets, so no new placement information is gained.

      * How to overcome: The solution is simply using tow independent hash functions.

   *F3b:
      *prediction: choosing a bucket randomly do not lead to choose better bucket. It is expected that it will be better than having one hash function but not as good as choosing a bucket by previous obtained information.  

      * observation: At alpha = 1.0, when I inspected successful lookup probe costs (including hash evaluations), one-choice required 3.452 probes. Picking the least-loaded of two candidates needed 3.571 probes. But giving two candidate buckets and picking one randomly gave the worst performance at 3.950 probes.

      * Gaps: I thought that having two random options would at least help balance keys better than a single choice, even if picked randomly. Surprisingly, random destination had the highest probe cost (3.950), which was worse than both least-loaded (3.571) and simple single-choice (3.452). 

      * Why: Random choice adds the computational cost of evaluating two hashes without using the load information. Randomness alone does not balance the load; it is the comparison rule (choosing the minimum) that creates balanced chains.

      * How to overcome: choosing bucket firstly by h1 hash function then in the case of non empty entry using the other hash function and compering two obtained entries can be helpfull. Based on results, comparing two entries of two hash functions in advance is worse than having only one hash function. 

   *F3c:
      *prediction: It is expected that having two hash functions and choosing a bucket which is emptier, has its own cost . The overhead is to process twice and jumping in memory to check two palces which cause latency.

      * Observation: At alpha = 1.0, the least-loaded two-choice policy had an average lookup cost of 3.571 probes, compared to 3.452 probes for standard one-choice. At low load factors, chains are already short (often 0 or 1 item), so evaluating two hashes and checking two memory locations added an extra overhead that outweighed the tiny reduction in chain length.

      Gaps: I predicted that the two-choice would  not be too faster  in total lookup operations because it always checks at least two entries . In reality, at alpha = 1.0, single-choice was actually slightly cheaper in total probes (3.452 vs 3.571) because it only computes one hash and accesses one bucket. so, there is no big gap between my prediction and obtained results.

      * Why: Each lookup pays for evaluating candidate hashes plus traversing chains. At moderate or low load factors, the chains in standard chaining are not long enough to justify the constant overhead of calculating a second hash.

      * How to overcome: The Power of Two Choices is only advantageous when the penalty of long chains heavily exceeds the fixed cost of evaluating two hashes and two memory reads.

Act3 :
   F4a:
      * Prediction: It is expected that If deletion is implemented naively by just marking an occupied entry as EMPTY (None), any subsequent key that probed past this entry during insertion will become unfindable (a false negative): insert key A at entry h, insert key B which collides at h and probes to (h+1), then naively delete key A. A lookup for key B will inspect entry h, see it empty, terminate early. Both Backward-Shift deletion and Tombstones will fix this, with Backward-Shift keeping probe lengths minimum without accumulating empty entries.

      * Observation: In the table m=5, the key k3 become unfindsble after deleting k2 naively (false nagative). However, it was found after backward shift by 2 probes and by using tomb stone by 3 probes.
      Other observation is found by looking at figures : the mean successful serarch probes are equal completely in linear probing and Roin Hood algorithm. However, variance of successful search probes and maximum successful search probes and unsuccessful search probes for rabin hood algorithm are much better than what is for linear probing algorithm.
      
      * Gaps: There is no gap between my prediction and observation. Naive deleting caused loosing data and resulted in false negative. 

      * Why: Naive deleting cut the link between elements in table with their source entry. Backward shift by replacement the elements in table repair the link and help to find it after 2 probes. Similarly, tombstone keep the track of deleted element and prevent early termination.  

      * How to overcome: As what mentioned in original Rabin Hood algorithm, all rules for insertion , deletion and lookup should be followed.


   F4b:
      * Prediction: Robin Hood early termination assumes that along any probe sequence, the displacement (distance from main entry)
      is non-decreasing. If I intentionally break this invariant an incoming key can wrongly displace an existing key or be placed out of order. During lookup with early termination, return a false negative for a key that is actually present in next entries.

      * Observation: By breaking the insertion rule of Rabin Hood Algorithm, lookup algorithm terminated early in entry 1 while the key c was available in entry 2. 
      
      * Gaps: As it is predicted, false negative was occurred because the Robin hood Algorithm assumes that the distances (caused by dispalcements) are non_descresing. By ordinary insertion the distances can be decreasing and cause early termination wrongly.  

      * Why: Ordinary insertion do not replace the richer element by the poorer one. So, the distance between element and it original entry can be too long. while lookup algorithm considers only the comparison of distances of the main element and element in the current entry. This difference causes early termination and consequently false negative.

      * How to overcome:As what mentioned in original Rabin Hood algorithm, all rules for insertion , deletion and lookup should be followed.

Act4 :
   F5:
      * Prediction: For reaching failure in this task we need at least 3 keys which refer to same entries in two tables to show the eternal loop. A,B and C are the elements to insert in cuckoo hash table. h1 refers them to the entry 0 in table 1 and h2 refers them to entry 2 in table 2 . A is inserted successfully. B evict A and B is inserted successfully then A inserted in table 2 successfully . by the insertion C the problem will appeaared. C evict B from table 1 to table 2 ,B evict A from table 2 to table 1,then A evic C from table 1 to table 2, again c evict B and so on.

      * Observation: Inserting 3 different key by two hash function h1=0 and h2 =0 , after 6 step system reached the first spet exectly and start to execute a infinit loop. 

      * Gaps: As predicted 3 different keys and two bad hash function were enough to reach failure. However, I did not predict the exact number of steps needed to face failure. 

      * Why: In fact the reason is the imposibility of place 3 keys in two places. So, according to original algorithm they push each other out of tables sequently. 

      * How to overcome:I believe Using convinient hash functions is the best solution. Choosing hash functions who are independent and with minimal collision plays the main role to overcome this obstacle. 
   F6:
      * Prediction: To define L (cutoff dilemma) we should obtain a trade off between the number of false warnings and the cost of rehashing and the risk of wasted work. As L gorws, the number of false warning  and the number of rehashing will decrease but the risk of wasted work will increase. 
      
      * Observation: When L is low the false warning rate reached 1 (100%), while wasted work caused only 83.0 replacements. As L increased to 24 and higher the false warnings decreased to zero, while wasted work boosted to 384.5 for L=64. The elbow was seen in L=16 where wasted work was 334.5 and false warning rate was 0.0862.

      * Gaps:The chain of successful replacements forr alpha = .44 was too longer than predictions.
      * Why: decreasing L halts the path to replacement entries before the deadlock(false warning).On the other hand, increasing L causesthe algorithm to continue circulating pointlessly within connected elements which contain several loops.

      * How to overcome: Detemine L optimally  or using graph detecting algorithm to prevent circuling pointlessly.
   F7:
      * Prediction: To predict maximum alpha with which there is no loop and every elements can be placed in tables without rehashing , if we have two tables of size m (cumulatively 2m) and n elements I predict alpha = 0.9 while n=m.

      * Observation: Considering result of this failure the insertion success  was 100% until the alpha passed the ration of .4348 and the ratio of m/n >=1.15. Within the critical range of 0.9 < m/n <= 1 (alpha = 0.5 to 0.55) the probability of success went to a free fall. Finally, within m/n =0.7 it reached absolut zero.

      * Gaps: The deline in performace was predicted to be linear but the system's behavior was like a cliff at alpha = 0.5.

      * Why: Seemingly, thetheory of Erdős–Rényi which is proved by different scientists says that when alpha reaches the half of tables entries the cuckoo hashing fail completely. 

      * How to overcome: The solution is resize the tables and rehash.
   F8:
      * Prediction: It is predicted that simple hash functions such as f(x)= x mod z which produce repetative keys can make cuckoo hashing fail easily. The alpha in which cuckoo hashing fail largely depends on that functions. All in All the cuckoo hashing can easily ends in failure by alpha even less the 0.2 if the hash functions are enough inefficient.
      
      * Observation: Naive linear modulo for all alpha = .1 till .45 faced full failure. Contrary to the predictions, Simple tabulation up to alpha =0.3 was stable and remain successful with th rate of 1.0; at alpha = 0.45 it reached 0.829 performance which is equal to the rate for independent hash2.

      * Gaps: It was expected that the independent hash 2 was significantly better than simple tabultion. however, they apearred equal or even simple tabulation was better.

      * Why: Seemingly,In 2011, two renowned theoretical computer scientists, Mihai Pătrașcu and Mikkel Thorup, proved mathematically in a groundbreaking paper (which won the STOC/JACM Best Paper award):

         Although Simple Tabulation is not a fully random hash function—being only 3-independent—its unique bitwise structure and XOR operations allow it to perform just like a fully random hash function in complex data structures such as Cuckoo Hashing and Linear Probing, effectively reducing failures caused by structured data to zero.

      * How to overcome:Using simple tabulation and independent hash2 to reach more success.
   F9:
      * Prediction:for prediction of defects of AI there are some faults can be made by AI such as failure to detect loops, fogetting to place last evicted element and problem with repetative keys.
      
      * Observation: For the first attempt, the AI generated a code with a fault in which when it confront an empty entry place the element there and return none to replace in other table. i=In second attempt there was a significant bug in plot by studying it became clear that code generated different random seeds for that experiment instead of same seeds. third fault was related to insertion of repetative key which should be recognized in the first step.

      * Gaps: It was predicted that AI has no fault in such ways.

      * Why:It can easily make fault if we focus only on finding a place for elements and forget about replacement of previous element. 

      * How to overcome:check the repeating key before insertion.


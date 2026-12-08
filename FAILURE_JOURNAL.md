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

   *F3b:
      *prediction: choosing a bucket randomly do not lead to choose better bucket. It is expected that it will be better than having one hash function but not as good as choosing a bucket by previous obtained information.  

   *F3c:
      *prediction: It is expected that having two hash functions and choosing a bucket which is emptier, has its own cost . The overhead is to process twice and jumping in memory to check two palces which cause latency.
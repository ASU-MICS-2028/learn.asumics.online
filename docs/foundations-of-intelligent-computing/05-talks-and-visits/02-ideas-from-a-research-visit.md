---
title: "Ideas from a research lab visit: imbalanced data, search heuristics and streaming models, a short map"
course: foundations-of-intelligent-computing
topic: talks-and-visits
order: 2
kind: pointer
video: {type: presenter, youtube: null}
sources:
  - "KB/ashesi/notes/Foundations of Intelligent Computing Systems/Personal notes.md (KB personal notes on the visits, the list of research terms only; nothing else from the visit used)"
  - "~/Projects/School/lessons/foundations-outline.md (row 05 02, ruling 8, cross-course links); foundations-taught.md (A1, B research visit row, C2 field trips public facts only, D10 garbled term names)"
  - "Google Research, research.google/locations/accra (read 29 Dec 2026, Accra listed among its locations; nothing else used)"
  - "Bennin K E, Keung J, Phannachitta P, Monden A and Mensah S, MAHAKIL, diversity based oversampling approach to alleviate the class imbalance issue in software defect prediction, IEEE Transactions on Software Engineering 44(6), 534-550, 2018 (online 2017), doi 10.1109/TSE.2017.2731766 (abstract only, read via Semantic Scholar's record of the ICSE 2018 journal-first entry; the IEEE Xplore page did not render for an automated fetch; full paper not read)"
  - "Yang X-S and Deb S, Cuckoo search via Levy flights, Proc. World Congress on Nature and Biologically Inspired Computing (NaBIC 2009), IEEE, 210-214, arXiv 1003.1594 (authors' arXiv copy read; three idealised rules p2, intensification and diversification p1, n = 15, alpha = 1 and pa = 0.25, only two parameters, compared with genetic algorithms and particle swarm optimisation)"
  - "Domingos P and Hulten G, Mining high-speed data streams, Proc. KDD 2000, ACM, 71-80, doi 10.1145/347090.347107 (authors' copy at homes.cs.washington.edu read; abstract, equation 1, the split rule in section 2, delta = 10^-7 in most experiments, one web-data run at 10^-2; R is one for a probability; the ACM page returned 403)"
  - "Zhang Y, Zuo T, Fang L, Li J and Xing Z, An improved MAHAKIL oversampling method for imbalanced dataset classification, IEEE Access 9, pp. 16030 to 16040, 2021 (online Dec 2020), doi 10.1109/ACCESS.2020.3047741, open access CC BY-NC-ND (abstract read via Semantic Scholar, the samples in each cluster split into two initial populations by the magnitude of the Mahalanobis distance)"
  - "SciPy, scipy.spatial.distance.mahalanobis documentation (formula with the inverse covariance matrix); the 1.41, 1.05 and 3.16 example computed with SciPy"
  - "Site pages linked: ML 03-04, ML 04-02, ML 05-01, Foundations 05-01"
---

# Ideas from a research lab visit: imbalanced data, search heuristics and streaming models, a short map

## What it is

This page explains four ideas from research talks: Mahalanobis distance, oversampling with MAHAKIL, the Hoeffding bound and cuckoo search.

### Two ways to measure distance

The usual measure of how close two records are is **Euclidean distance**, the straight-line distance you'd measure with a ruler. [Clustering and k-means](../../machine-learning-essentials/05-unsupervised-learning/01-clustering-and-k-means.md) works through it by hand.

Real columns often move together: taller children tend to weigh more. **Mahalanobis distance** allows for that. It uses the covariance matrix, a table of how much each column varies and how each pair moves together, so a gap that goes along the usual pattern counts for less than a gap that goes against it.

Take two columns, each scaled so its spread is 1, with a correlation of 0.8 (when one is high, the other usually is too). Point A at (1, 1) follows the pattern; B at (1, −1) goes against it. From the centre (0, 0), both are 1.41 away in Euclidean distance. In Mahalanobis distance, A is about 1.05 away and B about 3.16.

### Imbalanced classes, and MAHAKIL

A dataset is **imbalanced** when one class is much rarer than the other. A model can score high accuracy by always guessing the common class. [Confusion matrix, precision, recall and imbalanced data](../../machine-learning-essentials/04-evaluating-models/02-precision-recall-and-imbalance.md) shows why, and which scores to use instead.

One fix is **oversampling**: adding more examples of the rare class before training. The plainest way copies rare examples; methods such as SMOTE make up new ones instead.

Kwabena Ebo Bennin and four colleagues proposed MAHAKIL in *IEEE Transactions on Software Engineering* (online 2017). Their setting is **software defect prediction**: guessing which parts of a program are likely to contain bugs. According to the abstract, earlier methods that make up new examples, such as SMOTE, tend to raise false alarms and produce near-copies. MAHAKIL borrows from the way children inherit from two parents: it splits the rare class into two sub-groups, treats them as parents, and makes each new example inherit different traits from each, so the new data is more varied. The authors compared it with SMOTE and two methods like it, plain copying and no oversampling, on 20 public defect datasets from the PROMISE collection, each one release of a program, and five kinds of model. The abstract reports better results for every model, including fewer false alarms than the other oversampling methods. A later open-access paper that builds on MAHAKIL splits the rare examples into two groups by the size of their Mahalanobis distance.

### Learning from a stream: the Hoeffding bound

Some data never stops arriving, such as card payments. Pedro Domingos and Geoff Hulten's 2000 paper "Mining high-speed data streams" asks how a decision tree (a model that asks one question about the record at each fork, then the next; see [Decision trees](../../machine-learning-essentials/03-supervised-learning/04-decision-trees.md)) can learn while reading each example once.

The tool they use is the **Hoeffding bound**. Say you are averaging something whose values span a range \(R\), and you've seen \(n\) examples. With probability \(1 - \delta\), the true average is no more than \(\epsilon\) below the average you've seen, where

$$
\epsilon = \sqrt{\frac{R^2 \ln(1/\delta)}{2n}}
$$

In a **Hoeffding tree**, a fork waits until the best question beats the second best by more than \(\epsilon\). Then, with probability \(1 - \delta\), it has picked the same question it would have picked from unlimited data, and it splits. The bound holds whatever the shape of the data. With \(R = 1\) (right for a probability), \(\delta\) of one in ten million (the setting in most of the paper's experiments) and 1,000 examples, \(\epsilon\) is about 0.09.

### Search heuristics: metaheuristics and cuckoo search

Some problems have too many possible answers to try them all, such as the order in which a delivery van should make 30 stops. A **metaheuristic** is a general search strategy for such problems. It finds a good answer in reasonable time but doesn't promise the best one. Xin-She Yang and Suash Deb's 2009 paper describes the balance most of them strike: search near the best answers found so far, and keep exploring far away.

Their **cuckoo search** borrows from cuckoos, which lay their eggs in other birds' nests. Each nest holds one candidate answer. A new candidate is made by a random jump called a Lévy flight, mostly small steps with an occasional very long one, and it takes the place of a nest picked at random if it is better. The best nests are kept, and each round a share \(p_a\) of the worst nests is thrown away and rebuilt at random. The paper says only two settings matter, the number of nests and \(p_a\) (it used 15 and 0.25, with the step size fixed at 1). On its test problems, the paper reports cuckoo search beating genetic algorithms and particle swarm optimisation.

## In the course

On the last day of the seminar we visited Google Research's office in Accra and heard a research presentation. All we have from it is a short list of the terms we heard, and we kept no recording or handout. So this page teaches the terms from public sources only, and says nothing about the researchers' work. The term we noted was a variant of cuckoo search; this page covers the original. That afternoon's visit is in [Inside a carrier-neutral data centre](01-inside-a-data-centre.md).

## Further reading

- [Cuckoo search via Lévy flights](https://arxiv.org/abs/1003.1594), Xin-She Yang and Suash Deb, NaBIC 2009. Free on arXiv.
- [Mining high-speed data streams](https://homes.cs.washington.edu/~pedrod/papers/kdd00.pdf), Pedro Domingos and Geoff Hulten, KDD 2000. Authors' copy; see section 2.
- [MAHAKIL: diversity based oversampling approach to alleviate the class imbalance issue in software defect prediction](https://doi.org/10.1109/TSE.2017.2731766), Bennin and colleagues, *IEEE Transactions on Software Engineering* 44(6), 2018. Paywalled.
- [An improved MAHAKIL oversampling method for imbalanced dataset classification](https://doi.org/10.1109/ACCESS.2020.3047741), Yong Zhang and colleagues, *IEEE Access* 9 (2021). Open access.
- [scipy.spatial.distance.mahalanobis](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.mahalanobis.html), SciPy documentation.

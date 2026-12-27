---
title: Clustering and k-means
course: machine-learning-essentials
topic: unsupervised-learning
order: 1
video: {type: animation, youtube: null}
sources:
  - KB/ashesi/notes/Machine Learning Essentials/Lectures/Lecture 8.md (24:33 to 76:51)
  - School/Machine Learning Essentials/lectures/unsupervisedLearning.pptx (slides 6 to 28)
  - github.com/ASU-MICS-2028 mle-group-* repos (searched for any clustering; none found)
  - github.com/ASU-MICS-2028/mle-group-1-capstone knowledge/capstone-scope-rules.md (line 15)
---

# Clustering and k-means

## What you'll learn

How a computer can sort things into groups when nobody has told it what the groups are. You'll work through k-means by hand, see why you rescale your columns first, learn two ways to choose the number of groups and see where k-means goes wrong.

## Before you start

It helps to have read [Cleaning and preparing data](../02-preparing-data/01-cleaning-and-preprocessing.md), especially the part on rescaling numbers. If you've met [k-nearest neighbours](../03-supervised-learning/06-svm-knn-and-naive-bayes.md), you already know the idea of measuring how close two rows are.

## A shop with no labels

Auntie Adwoa runs a provisions shop in Kumasi. Her notebook has 300 customers, with how often each one comes in and how much they spend. She thinks there are about three kinds, and she wants to send each kind its own SMS offer: one to bring rare visitors back, one to thank her regulars, one for her big spenders.

Nobody has marked any customer as "regular" or "big spender". There is no answer column to learn from. So how can a computer find the groups for her, and how would it know whether three is right?

## Learning without answers

In the earlier lessons every row came with an answer, called a **label** (defaulted or repaid, say), and the model learnt to predict it. In **unsupervised learning** there are no labels. The computer has to find structure on its own. The most common job is **clustering**: putting rows into groups so that rows in the same group are alike and rows in different groups are not. Each group is a **cluster**.

The computer doesn't know what the groups mean. Deciding that one heap of customers is "big spenders" is still your job.

## How close are two customers?

To say two rows are alike, you need a way to measure how far apart they are. Take two customers, each described by two numbers: visits per month and items per visit. Yaw is at (7, 7) and Akua is at (8, 9).

The usual measure is the straight-line distance, called **Euclidean distance**:

$$d = \sqrt{(8 - 7)^2 + (9 - 7)^2} = \sqrt{1 + 4} \approx 2.24$$

(**Manhattan distance** just adds the gaps: 1 + 2 = 3.) k-means uses Euclidean distance. With more columns, square the gap in every column, add them up and take the square root.

## k-means, step by step

k-means gives every cluster a centre point, called the **centroid**, and each point belongs to the cluster whose centre is nearest. You choose the number of clusters, **k**, before you start. Then it repeats two steps:

```mermaid
flowchart TD
    A[Place k centres] --> B[Assign: each point joins its nearest centre]
    B --> C[Move: each centre goes to the average of its points]
    C --> D{Did any point change cluster?}
    D -- yes --> B
    D -- no --> E[Stop]
```

Here are six of Auntie Adwoa's customers:

| Customer | Visits per month | Items per visit |
|---|---|---|
| Ama | 2 | 3 |
| Kofi | 3 | 2 |
| Esi | 3 | 4 |
| Yaw | 7 | 7 |
| Akua | 8 | 9 |
| Kwame | 9 | 8 |

You can probably see two groups by eye. Let's see if k-means finds them with k = 2, starting from a bad guess: both centres sit in the top group, at Yaw's point P = (7, 7) and Akua's point Q = (8, 9).

To compare distances you don't need the square root. If one squared distance is smaller, so is the real distance. So the tables below show squared distances.

### Round 1

| Customer | To P (7, 7) | To Q (8, 9) | Joins |
|---|---|---|---|
| Ama (2, 3) | 25 + 16 = 41 | 36 + 36 = 72 | P |
| Kofi (3, 2) | 16 + 25 = 41 | 25 + 49 = 74 | P |
| Esi (3, 4) | 16 + 9 = 25 | 25 + 25 = 50 | P |
| Yaw (7, 7) | 0 | 1 + 4 = 5 | P |
| Akua (8, 9) | 1 + 4 = 5 | 0 | Q |
| Kwame (9, 8) | 4 + 1 = 5 | 1 + 1 = 2 | Q |

Now move each centre to the average of its members. Average each column separately, because a centre is a point, not a single number:

- P's members are Ama, Kofi, Esi and Yaw: \(\big(\tfrac{2+3+3+7}{4}, \tfrac{3+2+4+7}{4}\big) = (3.75, 4)\)
- Q's members are Akua and Kwame: \(\big(\tfrac{8+9}{2}, \tfrac{9+8}{2}\big) = (8.5, 8.5)\)

### Round 2

| Customer | To P (3.75, 4) | To Q (8.5, 8.5) | Joins |
|---|---|---|---|
| Ama | 4.06 | 72.5 | P |
| Kofi | 4.56 | 72.5 | P |
| Esi | 0.56 | 50.5 | P |
| Yaw | 19.56 | 4.5 | Q |
| Akua | 43.06 | 0.5 | Q |
| Kwame | 43.56 | 0.5 | Q |

Yaw has switched to Q. Move the centres again:

- P: Ama, Kofi, Esi gives \((8/3, 3) \approx (2.67, 3)\)
- Q: Yaw, Akua, Kwame gives \((8, 8)\)

### Round 3

Every customer is still nearest the same centre as before (Yaw's squared distance is 2 to Q and about 34.8 to P). Nothing changed, so k-means stops.

## What k-means is trying to make small

k-means is chasing one number: the total of every point's squared distance to its own centre. This is called the **within-cluster sum of squares**, written \(J\):

$$J = \sum_{i=1}^{n} \lVert x_i - \mu_{z_i} \rVert^2$$

Here \(x_i\) is point \(i\), \(z_i\) is the cluster it's in, \(\mu_{z_i}\) is that cluster's centre, and the bars squared mean the squared distance between them. If \(J\) is small, the clusters are tight; if it's big, points are spread far from their centres.

In our example, \(J\) went 109 (first assignment), 29.75 (first move), 14.69 (second assignment), 6.67 (second move). Each step can only lower \(J\) or leave it the same. Assigning a point to a nearer centre shrinks its distance, and the average is the point with the smallest total squared distance to its cluster. \(J\) can't go up, and there are only so many ways to split the points, so k-means always stops.

It doesn't always stop at the best answer, though. It stops when no single step helps, which can be a **local optimum**: a grouping that can't be improved by one more round, but isn't the best possible grouping.

Here's the hand example in scikit-learn, starting from the same two centres:

```python
from sklearn.cluster import KMeans

# visits per month, items per visit
customers = [[2, 3], [3, 2], [3, 4], [7, 7], [8, 9], [9, 8]]
names = ["Ama", "Kofi", "Esi", "Yaw", "Akua", "Kwame"]

# Start from the same bad centres as the hand example: Yaw and Akua
km = KMeans(n_clusters=2, init=[[7, 7], [8, 9]], n_init=1).fit(customers)

print(dict(zip(names, km.labels_.tolist())))
# {'Ama': 0, 'Kofi': 0, 'Esi': 0, 'Yaw': 1, 'Akua': 1, 'Kwame': 1}
print(km.cluster_centers_.round(2).tolist())   # [[2.67, 3.0], [8.0, 8.0]]
print(round(km.inertia_, 2))                   # 6.67 (scikit-learn calls J "inertia")
```

## Rescale your columns first

If one column runs into hundreds of cedis and another counts visits, the cedis swamp the distance, so rescale first as in [Cleaning and preparing data](../02-preparing-data/01-cleaning-and-preprocessing.md). Here's the difference on 300 made-up customers, 100 of each kind:

```python
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

rng = np.random.default_rng(1)
# Made-up shop with three kinds of customer, 100 of each:
# rare visitors, frequent visitors, and big spenders
visits = np.concatenate([rng.normal(2, 1, 100), rng.normal(10, 1, 100), rng.normal(6, 1, 100)])
spend = np.concatenate([rng.normal(400, 150, 100), rng.normal(400, 150, 100), rng.normal(1200, 150, 100)])
X = np.column_stack([visits, spend])   # visits per month, GH₵ spent per month

def centres(data):
    labels = KMeans(n_clusters=3, n_init=10, random_state=0).fit_predict(data)
    # average visits and spend of each cluster, in the original units
    return sorted([round(X[labels == c, 0].mean()), round(X[labels == c, 1].mean())] for c in range(3))

print(centres(X))        # [[6, 311], [6, 529], [6, 1196]]
Xs = StandardScaler().fit_transform(X)
print(centres(Xs))       # [[2, 397], [6, 1187], [10, 422]]

for k in range(2, 7):
    km = KMeans(n_clusters=k, n_init=10, random_state=0).fit(Xs)
    print(k, round(km.inertia_), round(silhouette_score(Xs, km.labels_), 2))
# 2 323 0.51
# 3 63 0.74
# 4 50 0.63
# 5 42 0.5
# 6 35 0.38
```

Without rescaling, every cluster averages 6 visits: k-means cut the customers into low, middle and high spend and mixed the rare visitors in with the regulars. After rescaling (each column to an average of 0 and a standard deviation of 1), it finds the three real groups: about 2, 10 and 6 visits.

## Choosing k

The loop at the end of that code tries k from 2 to 6. It prints two things for each k.

### The elbow method

The middle column is \(J\). It always falls as k grows (with one centre per point it's zero), so don't look for the smallest \(J\). Look for where adding a cluster stops helping much.

Here \(J\) drops from 323 to 63 going from 2 to 3 clusters, then only to 50, 42 and 35. If you plot it, the line bends sharply at k = 3, like an elbow. That bend is your pick. On real data the bend is often soft, and two people can read it differently.

### The silhouette score

The course only covered the elbow. The silhouette score is a common second check, and it's the last column. It runs from −1 to 1 and compares how close each point is to its own cluster with how close it is to the next nearest one, so higher means tighter, better-separated clusters. Here the highest is 0.74 at k = 3, which agrees with the elbow.

### Let the decision have a say

Both methods measure how neat the clusters look, not whether they're useful. If Auntie Adwoa can only afford three SMS offers, k = 3 is the answer even if the silhouette prefers 4. Use the scores to rule out bad choices, then choose k from what you'll do with the groups.

## Where k-means goes wrong

### Random starts

Plain k-means picks its starting centres at random, and a bad start can leave it at a local optimum. Here's the 300-customer data again (this uses `Xs` and `KMeans` from the code above, so run it straight after), with ten different random starts:

```python
for init in ["random", "k-means++"]:
    print(init, [round(KMeans(n_clusters=3, init=init, n_init=1, random_state=s).fit(Xs).inertia_)
                 for s in range(10)])
# random [323, 63, 63, 63, 63, 63, 328, 63, 328, 63]
# k-means++ [63, 63, 63, 63, 63, 63, 63, 63, 63, 63]
```

Three of the ten random starts got stuck with \(J\) above 320, with two real groups lumped together. Two fixes help:

- A method called k-means++ picks the first centre at random, then picks each next centre with a chance that grows with its squared distance from the nearest centre already chosen. The starting centres end up spread out across the data.
- Several restarts: run k-means a number of times from different starts and keep the run with the lowest \(J\). In scikit-learn, `n_init=10` does ten runs. Since version 1.4, it uses k-means++ and one run unless you ask for more.

### Odd shapes and different sizes

Every point joins its nearest centre, so k-means draws straight borders halfway between centres. It works best on round blobs of similar size, and it always returns exactly k clusters, even if the data has no groups at all. A ring or a long curved band gets chopped into pieces, and a big spread-out group can lose points to a small neighbour's centre or get split in two.

### Outliers

Centres are averages, and one extreme point can drag an average a long way. Add a caterer to our six customers who comes 21 times a month and buys 21 items each visit. With k = 2, k-means gives the caterer a cluster alone and lumps all six others into one group with a centre at (5.33, 5.5). Check for outliers before you cluster, and decide whether they're errors or a real group of their own.

## In the course

None of the public group repos use clustering. Group 4's prosit work isn't public. The capstone rules allowed clustering if it fed a real decision, but no group's capstone took that route.

## Revision

**Key points**

- Unsupervised learning has no labels. Clustering puts similar rows in the same group.
- k-means repeats two steps, assign each point to its nearest centre and move each centre to the average of its points, until nothing changes.
- It lowers the within-cluster sum of squares at every step, but it can stop at a local optimum. k-means++ and several restarts help.
- Rescale your columns first, or the column with the biggest numbers decides everything.
- The elbow and the silhouette score help rule out bad values of k. The final choice should fit the decision.
- k-means struggles with odd shapes, clusters of very different sizes and outliers.

**Definitions**

- **Unsupervised learning**: finding structure in data that has no labels.
- **Cluster**: a group of rows that are more like each other than like rows in other groups.
- **Centroid**: the centre of a cluster, the average of its points.
- **Within-cluster sum of squares** (\(J\), or inertia): the total squared distance from each point to its own centre.
- **Local optimum**: a result one more step can't improve, which may still not be the best possible.
- **k-means++**: a way of choosing spread-out starting centres.
- **Silhouette score**: a number from −1 to 1 for how well each point fits its cluster compared with the next nearest one.

**Practice questions**

1. Four points: A (2, 3), B (3, 1), C (8, 9), D (9, 8). Run k-means with k = 2, starting with centres at A and B. Where do the centres end up?

    ??? note "Answer"
        Round 1 (squared distances): A joins A and B joins B. C is 72 from A and 89 from B, and D is 74 from A and 85 from B, so both join A. Move: the first centre goes to the average of A, C and D: \((19/3, 20/3) \approx (6.33, 6.67)\). The second stays at (3, 1). Round 2: A is about 32.2 from (6.33, 6.67) and 5 from (3, 1), so it switches to the second centre. C and D stay with the first. Move: (8.5, 8.5) and (2.5, 2). Round 3: nothing changes, so it stops there.

2. You cluster mobile-money agents and get these values of \(J\) for k = 1 to 6: 900, 410, 150, 130, 118, 110. Which k does the elbow suggest, and why?

    ??? note "Answer"
        k = 3. Going from 2 to 3 clusters cuts \(J\) by 260, but each cluster after that only cuts it by 20, 12 and 8. The bend is at 3.

3. A clinic network clusters its 40 clinics to plan supervision visits. The elbow is unclear, and the silhouette score is highest at k = 6. The district has three supervisors, each covering one group. What k would you use?

    ??? note "Answer"
        Probably k = 3, as long as its silhouette score isn't much worse and the three groups make sense on the map. Six neat clusters don't help if only three people can act on them.

## Further reading

- [Clustering](https://developers.google.com/machine-learning/clustering), a free short course from Google that covers k-means and its limits
- [Clustering in scikit-learn](https://scikit-learn.org/stable/modules/clustering.html), the library's guide, with pictures of where each method works and fails
- [Selecting the number of clusters with silhouette analysis](https://scikit-learn.org/stable/auto_examples/cluster/plot_kmeans_silhouette_analysis.html), a worked scikit-learn example
- [An Introduction to Statistical Learning](https://www.statlearning.com/), a free textbook; chapter 12 covers unsupervised learning and k-means

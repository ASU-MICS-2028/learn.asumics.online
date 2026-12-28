---
title: "Kubernetes basics: pods, deployments and self-healing"
course: cloud-computing
topic: containers-and-microservices
order: 2
video: {type: animation, youtube: null}
sources:
  - School/Cloud Computing/lectures/week03_lecture.pptx (slides 11, 15 to 21)
  - School/Cloud Computing/Complete/prosit 1/week03_lab-Students.docx (Lab 3, Part C and starter server.js)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 4.md (18:05, 33:36, 46:13 to 46:23)
  - School/Cloud Computing/final exam/index.html (Kubernetes section)
  - kubernetes.io/docs/concepts/overview/ (name, 2014, self-healing)
  - kubernetes.io/docs/concepts/workloads/pods/ (smallest unit, disposable pods, node failure)
  - kubernetes.io/docs/concepts/workloads/controllers/deployment/ (manifest shape, pod names, 25% defaults, rollout undo)
  - kubernetes.io/docs/concepts/architecture/controller/ (desired and current state)
  - kubernetes.io/docs/concepts/overview/components/ (control plane and node parts)
  - kubernetes.io/docs/concepts/workloads/pods/probes/ (liveness, readiness, startup, failureThreshold 3)
  - kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/ (pods stay bound 5 minutes after a node problem)
  - aws.amazon.com/eks/pricing/ (USD 0.10 per cluster per hour)
  - cloud.google.com/kubernetes-engine/pricing (free tier credit, one zonal or Autopilot cluster)
  - azure.microsoft.com/en-us/pricing/details/kubernetes-service/ (AKS Free tier)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-1 (docs/tech-choices.md lines 41 and 318, docs/study-manual.md lines 170 and 174)
---

# Kubernetes basics: pods, deployments and self-healing

## What you'll learn

What pods and deployments are, how Kubernetes puts things right by itself when a container crashes, a pod is deleted or a machine dies, and when a team shouldn't use Kubernetes at all.

## Before you start

You should know what a container is and how an image gets built from a Dockerfile. [Virtual machines, containers and Docker](01-virtual-machines-and-containers.md) covers that. It also helps to have read [scalability, elasticity and fault tolerance](../02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md), because self-healing is fault tolerance done by software.

## Two o'clock in the morning

Picture a small team in Tamale running a service that sends farmers the day's crop prices. They've packed it into a container and started three copies on a server, so one copy can fail without the app going down.

At 2 a.m. one copy runs out of memory and stops. Nothing restarts it. A week later a second copy hangs. Docker still lists it as up, but every request sent to it times out, and farmers in Bolgatanga see a spinning wheel. Nobody notices until an extension officer calls to complain the next morning.

Docker starts containers. Keeping them alive and healthy all night is a different job. So how do you get software to watch your containers for you, and fix them without waking anyone up?

## From running containers to looking after them

Looking after dozens of containers across several machines means constant questions. Which machine has room for a new copy? If a machine dies, where do its containers go? Doing this by software is called **container orchestration** (like a conductor keeping an orchestra together).

**Kubernetes** is the most common tool for this. The name is Greek for helmsman or pilot, the person who steers a ship. People shorten it to K8s, because there are eight letters between the K and the s. Google released it as open source in 2014, building on years of running its own services this way.

A **cluster** is a group of machines that Kubernetes manages as one, and each machine in it is a **node** (a physical server or a virtual machine). You talk to the cluster with a command-line tool called **kubectl**. Minikube and Kind both run a small cluster on a laptop, which is enough for this lesson.

## Pods: the smallest thing Kubernetes runs

Kubernetes doesn't run bare containers. It wraps them in a **pod**, the smallest unit you can create and manage.

A pod holds one or more containers that always run together on the same node. Containers in one pod share a network address and can share storage, a bit like traders sharing one market stall. Most pods hold just one container.

Pods are disposable, and the Kubernetes docs say you'll rarely create them directly. A pod stays on its node until it finishes, someone deletes it, or the node fails or runs short of resources. When a pod goes, it doesn't come back. A new pod, with a new name, takes its place.

## Deployments: describing what you want

The Tamale team gave orders: "Start a container. Start another. Start a third." The orders ran once. When a copy died, nothing ran them again.

The other way is to describe what you want: "There should always be three copies of the crop-prices service", and hand that to something that keeps checking it. This is what a **Deployment** does in Kubernetes. You write down the **desired state** (three copies of this image), and Kubernetes keeps comparing it with the **current state** (what is actually running). When the two differ, it acts.

Many Ghanaian houses have a polytank with a float valve inside. You never tell the valve "let in 200 litres now". When the level drops, it opens; when the tank is full, it closes. You set the level once, and the valve keeps it there for years.

Kubernetes calls this a **control loop**, and it runs over and over:

```mermaid
flowchart LR
    W["You write the desired state<br/>(3 copies of crop-prices)"] --> S["Kubernetes stores it"]
    S --> C{"Does what's running<br/>match what's wanted?"}
    C -->|yes| WAIT["Wait a moment"]
    WAIT --> C
    C -->|"no: too few"| ADD["Start new pods"]
    C -->|"no: too many"| DEL["Remove extra pods"]
    ADD --> C
    DEL --> C
```

Under the hood a Deployment doesn't hold the pods itself. It creates a **ReplicaSet**, whose only job is to keep the right number of matching pods running. The Deployment sits on top and handles updates.

## Reading a Deployment file

You can create a Deployment with one command, as we did in the lab. But teams usually write it in a file and keep it in Git next to the code, so anyone can see what is meant to be running. The file is in **YAML**, a plain-text format made of indented `key: value` lines.

Here is a minimal Deployment for the crop-prices service. It follows the shape of the example on the Kubernetes Deployments page. It's illustrative (the image name is made up), but valid as written.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: crop-prices
spec:
  replicas: 3
  selector:
    matchLabels:
      app: crop-prices
  template:
    metadata:
      labels:
        app: crop-prices
    spec:
      containers:
        - name: crop-prices
          image: registry.example.com/crop-prices:1.0.0
          ports:
            - containerPort: 8080
          livenessProbe:
            httpGet:
              path: /livez
              port: 8080
          readinessProbe:
            httpGet:
              path: /readyz
              port: 8080
```

Line by line:

- `kind: Deployment` says what sort of object this is. `replicas: 3` is the desired state.
- `selector.matchLabels` tells the Deployment which pods are its own. **Labels** are short `name: value` tags you attach to objects, and here the Deployment looks for pods tagged `app: crop-prices`.
- `template` is the pattern for each new pod. Its labels must match the selector, or Kubernetes refuses the file.
- `containers` gives the image, the port and two health checks, covered below.

You send the file to the cluster with:

```bash
kubectl apply -f crop-prices.yaml
```

Change `replicas: 3` to `replicas: 5`, apply again, and Kubernetes starts two more pods.

## Self-healing: watching a pod come back

To see the control loop work, delete a pod yourself. First list the pods:

```text
$ kubectl get pods
NAME                           READY   STATUS    RESTARTS   AGE
crop-prices-5d8f7c9b6d-4xk2p   1/1     Running   0          10m
crop-prices-5d8f7c9b6d-9qz7r   1/1     Running   0          10m
crop-prices-5d8f7c9b6d-tn5wb   1/1     Running   0          10m
```

Each name is the Deployment's name, a code for this version of the pod template, and a few random characters. Now delete one pod and keep watching (`-w` means watch for changes):

```bash
kubectl delete pod crop-prices-5d8f7c9b6d-9qz7r
kubectl get pods -w
```

Within seconds you see something like this (the names and timings are illustrative):

```text
NAME                           READY   STATUS              RESTARTS   AGE
crop-prices-5d8f7c9b6d-4xk2p   1/1     Running             0          11m
crop-prices-5d8f7c9b6d-tn5wb   1/1     Running             0          11m
crop-prices-5d8f7c9b6d-hb6mz   0/1     ContainerCreating   0          2s
crop-prices-5d8f7c9b6d-hb6mz   1/1     Running             0          4s
```

A new pod, `hb6mz`, took the deleted one's place.

### Who does the work

The **control plane** is the set of programs that run the cluster: the API server, which every request to the cluster passes through; etcd, where the cluster stores everything it knows, including your desired state; the scheduler, which picks a node for each new pod; and the controller manager, which runs the control loops. On every node, a **kubelet** starts and stops that machine's containers when the control plane asks.

When you deleted the pod, the controller manager saw two pods where three were wanted and asked the API server for a new one. The scheduler picked a node, and that node's kubelet pulled the image and started it.

### Three kinds of failure

If the container inside a pod crashes, the kubelet on that node restarts it in the same pod. You'll see the RESTARTS number go up. Back in Tamale, this alone would have fixed the 2 a.m. memory crash.

If a pod is deleted, the ReplicaSet creates a new one, as you saw.

If a whole node dies, the pods on it die with it. After about five minutes by default, a controller treats those pods as lost and creates replacements, and the scheduler puts them on healthy nodes. On a one-machine Minikube cluster there's nowhere else to go.

## Health checks: catching a stuck container

A crash is easy to spot. A container that's alive but stuck, like the second Tamale copy, isn't. So Kubernetes asks each container a question at regular intervals. These questions are called **probes**, and the app answers them at a web address such as `/livez`. It's the same idea as the load balancer and auto scaling group in the [fault tolerance lesson](../02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md), one level down: per container instead of per server. There are three kinds.

A **liveness probe** asks: are you stuck? If the container fails it too many times in a row (three by default), the kubelet kills the container and starts it again. This catches the hung copy.

A **readiness probe** asks: can you take requests right now? If the answer is no, Kubernetes keeps the container running but stops sending it traffic until it passes again. Traffic reaches pods through a **Service**, one fixed address that passes requests to whichever matching pods are ready, so a pod that fails readiness simply stops getting requests. This suits a container that's alive but busy loading data, where a restart wouldn't help.

A **startup probe** is for slow starters. While it's set and hasn't passed yet, Kubernetes holds off the other two checks, so a container that takes a minute to boot isn't killed by its liveness probe halfway through.

Be careful with liveness probes. If the liveness check also tests the database, then a short database outage makes every pod fail at once, and Kubernetes restarts all of them for no reason. Keep the liveness check cheap (is the app itself answering?) and put deeper checks in readiness. That's why the file above gives each probe its own path. Lab 3's `/health` only reported that the app was up, so both probes could have shared it there.

## Updates without downtime

The same loop handles new versions. To move to version 1.1.0, change the image line and apply the file again, or run:

```bash
kubectl set image deployment/crop-prices crop-prices=registry.example.com/crop-prices:1.1.0
```

The Deployment makes a new ReplicaSet and swaps pods over a few at a time. By default it keeps at least 75% of the wanted pods up during the change, and never runs more than 125% (the docs call these 25% max unavailable and 25% max surge). This is called a **rolling update**.

If 1.1.0 is broken, one command puts the old version back:

```bash
kubectl rollout undo deployment/crop-prices
```

A new pod that never passes readiness gets no traffic, so a bad release stalls instead of taking the service down.

## Do you even need Kubernetes?

Someone has to run the control plane, keep it updated and pay for it. Amazon's EKS, for example, charges for the control plane by the hour before any of your containers run. Azure and Google have free tiers with limits.

So ask first. How many services do you have? Who will keep the cluster patched? Does an hour down at 2 a.m. mean lost money, or an apology on WhatsApp? Does the bill fit the budget?

If you skip Kubernetes, know what you're giving up. Docker's own restart policy brings back a container that exits, so it covers crashes. It doesn't restart a container whose health check fails, so the hung Tamale copy would stay hung. A hang needs something that acts on the health check. In the [fault tolerance lesson](../02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md), a load balancer and an auto scaling group did that for Group 1, one whole server at a time.

What matters is whether your app has enough parts and enough traffic to need a conductor.

## In the course

The lecture only named Kubernetes and its main objects (pods, deployments and services), and spent a minute on liveness and readiness probes. The rest we learnt from the slides and in Lab 3. In the lab each team ran a Deployment on Minikube or Kind, scaled it to three replicas, deleted a pod and watched it come back.

The first prosit asked each team to design a platform connecting smallholder farmers with the people who advise them. Kubernetes came up in the lab, but none of the public prosit repos runs it.

- Group 1 ran their containers with Docker Compose (a tool that starts a set of containers from one file on one machine) on EC2 (AWS's rented virtual servers). They wrote down why they turned Kubernetes down: about USD 73 a month just for the control plane. [Group 1's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-1)
- Group 2's work on the farmer platform isn't public.
- Group 3's public repos don't use Kubernetes either. [Group 3's farmer platform repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-1)

## Revision

**Key points**

- A pod wraps one or more containers that run together. Pods are disposable: when one goes, a new one with a new name replaces it.
- A Deployment holds your desired state (for example, three copies of an image). A control loop keeps comparing it with what's running and fixes any gap.
- Kubernetes heals three kinds of failure: a crashed container is restarted, a missing pod is replaced, and pods on a dead node are rebuilt on healthy nodes.
- A liveness probe failing gets a container restarted. A readiness probe failing stops traffic to it without a restart.

**Definitions**

- **Container orchestration**: software that starts, places, watches and replaces containers across many machines.
- **Pod**: the smallest unit Kubernetes runs; one or more containers sharing a network address and storage.
- **Deployment**: an object that keeps a set number of identical pods running and handles updates to them.
- **ReplicaSet**: the object a Deployment creates to hold the pod count steady.
- **Control plane**: the programs that run the cluster (API server, etcd, scheduler, controller manager).
- **Service**: one fixed address that passes requests to whichever matching pods are ready.

**Practice questions**

1. A Deployment asks for four replicas. Someone deletes two of the pods by hand. What does the pod list look like a minute later, and which part of Kubernetes made that happen?

    ??? note "Answer"
        Four running pods again, two of them new with new names. The ReplicaSet's control loop (run by the controller manager) saw two where four were wanted and asked for two more; the scheduler picked nodes, and their kubelets started the containers.

2. A health records service takes about 90 seconds to load its data when it starts. A teammate adds a liveness probe, and now the pods restart over and over and never come up. What's going on, and what would you change?

    ??? note "Answer"
        The liveness probe checks before the app has finished loading, fails three times, and the kubelet restarts the container, which starts the 90-second load again. Add a startup probe so liveness checks wait until the app is up (or give the liveness probe an initial delay), plus a readiness probe so the pod gets no traffic until it can answer.

3. A team of four is building a farmer app with one API and one database for a small pilot in three districts. One member wants to put it all on Kubernetes "because that's what real companies use". What would you ask before agreeing?

    ??? note "Answer"
        How much traffic there is (one API for a pilot is light), who will patch the cluster, and whether the bill fits the budget. Then what they actually need. Docker's restart policy on one server covers crashes. A hung app is different: plain Docker won't restart a container that fails its health check, so they'd need something that acts on it, such as a load balancer with an auto scaling group. They can move to Kubernetes later if the app grows.

## Further reading

- [Kubernetes overview](https://kubernetes.io/docs/concepts/overview/), the official explanation
- [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/), the official page, with a worked rolling update
- [Liveness, readiness and startup probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/), when to use each one
- [Learn Kubernetes basics](https://kubernetes.io/docs/tutorials/kubernetes-basics/), the free official tutorial
- [Minikube](https://minikube.sigs.k8s.io/docs/start/), for running a small cluster on your laptop

---
title: "Virtual machines, containers and Docker"
course: cloud-computing
topic: containers-and-microservices
order: 1
video: {type: mixed, youtube: null}
sources:
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 4.md (00:50 to 01:47, 13:49 to 17:28, 30:34 to 36:14, 43:52 to 44:52)
  - KB/ashesi/notes/Cloud Computing/Lectures/Lecture 2.md (21:52)
  - KB/ashesi/notes/Cloud Computing/Study Session 1.md (virtualisation and hypervisors)
  - School/Cloud Computing/lectures/week03_lecture.pptx (slides 4 to 10)
  - School/Cloud Computing/Complete/prosit 1/week00_lab.docx (Lab 0, Part D)
  - School/Cloud Computing/Complete/prosit 1/week03_lab-Students.docx (Lab 3, Parts A and B)
  - Docker docs (docs.docker.com/build/cache/, docs.docker.com/build/building/multi-platform/)
  - github.com/ASU-MICS-2028/cc-group-1-prosit-2 (docs/adr/0005-hosting-delivery-and-operations.md lines 30, 36 to 37 and 47, backend/Dockerfile lines 1 to 4)
  - github.com/ASU-MICS-2028/cc-group-2-prosit-3 (docker-compose.yml lines 15 to 68)
  - github.com/ASU-MICS-2028/cc-group-3-prosit-3 (Dockerfile lines 1 to 7 and 28 to 31, changes/20-bridge.md line 12)
---

# Virtual machines, containers and Docker

## What you'll learn

Why code that runs on your laptop breaks on someone else's, and two fixes: virtual machines and containers. You'll also write a small Dockerfile, build an image and run it.

## Before you start

Read [What cloud computing is](../01-cloud-foundations/01-what-is-cloud-computing.md), which explains virtualisation in a few lines. You don't need Docker installed to follow along, but it helps.

## "But it works on my machine"

Esi has written a small app that shows market prices for maize, rice and yam. It runs perfectly on her laptop. She sends the code to Yaw so he can add a feature.

On Yaw's laptop it crashes at once: he has an older Python. When he installs the right one, a library wants a different version of another library. When that's fixed, a file path breaks because Esi uses a Mac and Yaw uses Windows. Two evenings later, he still hasn't started his feature.

The trouble was everything around the code: the operating system, the language version, the libraries and their versions, the settings. Esi's laptop had the right mix by luck, and nobody wrote it down. How do you send the whole mix along with the code, so it runs the same everywhere?

## First answer: ship a whole computer

One way is to stop sending code and send a computer instead.

A **virtual machine** (VM) is a pretend computer made of software, with its own operating system (OS), memory, disk and programs. A program called a **hypervisor** runs on the real machine (the **host**) and gives each VM a slice of its processor, memory and disk. VirtualBox and VMware are hypervisors you can install on a laptop. Cloud providers run their own on their servers.

So Esi could install Linux in a VM, set up the right Python and libraries inside it, then export the whole VM as one file. Yaw opens the file in the same hypervisor and gets Esi's exact set-up, with nothing to install.

It works, and the isolation is strong. A crash or a break-in inside one VM can't easily reach another. You can even run Windows in one VM and Linux in the next on the same host.

## What the VM costs you

Her app is a few kilobytes of code. The VM file is several gigabytes, because it carries a full operating system and everything it starts at boot.

Now put ten apps on one server, each in its own VM. Ten copies of an OS run side by side, each holding memory before your apps get any. Each takes minutes to boot, and each has to be patched.

## Second answer: ship only what the app needs

The trick is in how an operating system is built. It has a core part called the **kernel**. The kernel is the piece that's always running: it hands out memory, schedules programs on the processor, and talks to the disk and the network. Everything else in the OS (the tools, the libraries, the settings files) sits on top of it.

Esi's app needs things from the top part: the right Python, libraries and files. The kernel underneath is much the same on every Linux machine.

A **container** packs the app with that top part only, and borrows the kernel from the host. On the host it's an ordinary process (a running program), but walled off by the Linux kernel: it gets its own files, network address and list of processes, and can't see the other containers. Docker is the most common tool for making and running containers.

```mermaid
flowchart TB
    subgraph VMs["Three apps in virtual machines"]
        direction TB
        A1["App A"] --- O1["Full OS"]
        A2["App B"] --- O2["Full OS"]
        A3["App C"] --- O3["Full OS"]
        O1 --- H1["Hypervisor"]
        O2 --- H1
        O3 --- H1
        H1 --- S1["Physical server"]
    end
    subgraph Cs["Three apps in containers"]
        direction TB
        B1["App A + its libraries"] --- K["Host OS and its kernel<br/>(shared by every container)"]
        B2["App B + its libraries"] --- K
        B3["App C + its libraries"] --- K
        K --- S2["Physical server"]
    end
```

With nothing to boot, a container starts in about a second. It's smaller too: the image for Esi's app, built later in this lesson, came to about 225 MB on disk, against several gigabytes for her VM file.

### What sharing the kernel means

The walls are thinner than a VM's: a container that breaks out through a kernel flaw reaches the host and the other containers. For apps that must be kept well apart, VMs are safer, which is why cloud providers usually run your containers inside VMs anyway.

A Linux container needs a Linux kernel. On a Mac or a Windows laptop, Docker Desktop quietly runs one small Linux VM and puts all your containers inside it.

A container also runs straight on the host's processor, so an image is built for one kind. Most laptops and servers use Intel or AMD chips (`amd64`); newer Macs and some cloud servers, such as AWS's Graviton machines, use ARM chips (`arm64`). An image built for one won't run natively on the other. Docker can fake the other chip (emulation), but slowly.

## Images and containers

An **image** is the package: a read-only bundle of the app, its libraries, its settings and the command to run at start-up. It sits on disk and does nothing.

A **container** is a running copy of an image. You can start many containers from one image, each with its own walled-off space.

Images are built in **layers**. Each step of the build adds one layer on top of the last, and Docker remembers each layer. If a step and everything before it haven't changed, Docker reuses the saved layer instead of running the step again.

## What each line does

A **Dockerfile** is a plain text file of instructions for building an image. Here's one for Esi's price app, a small Python web app in `app.py` whose libraries (Flask, plus the Gunicorn web server to run it) are listed in `requirements.txt`:

```dockerfile
FROM python:3.12-slim
RUN useradd appuser
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
USER appuser
EXPOSE 5000
CMD ["gunicorn", "-b", "0.0.0.0:5000", "app:app"]
```

- `FROM python:3.12-slim` starts from a ready-made image with Python 3.12 on a cut-down Debian Linux. "Slim" images leave out tools you won't need, so there's less to download.
- `RUN useradd appuser` creates an ordinary user, and `USER appuser` near the end switches to it, so the app doesn't run as `root` (the all-powerful administrator).
- `WORKDIR /app` makes `/app` the folder the next steps work in.
- `COPY` copies files from your folder into the image, and `RUN pip install ...` installs the libraries. The library list goes in first, then the code; the next section explains why.
- `EXPOSE 5000` notes which **port** the app listens on (a port is a numbered door that network traffic comes in through). It's a label; it doesn't open anything by itself.
- `CMD [...]` is the command a container runs when it starts.

### Why the order matters

Here's a tempting way to write the middle of it:

```dockerfile
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
```

It works. But `COPY . .` copies all your code in one step, so changing one line of code changes that layer. Every layer after it is rebuilt too, so Docker downloads and installs all your libraries again, on every build.

In the version above, everything that rarely changes comes before the code, which changes often. Edit `app.py` and build again: the output marks the earlier steps as `CACHED` and only runs the steps from `COPY app.py` onwards.

## Build, run and share

With the Dockerfile, `app.py` and `requirements.txt` in one folder, two commands take you from files to a running app.

```bash
docker build -t market-prices:1.0 .
docker run -d -p 8080:5000 market-prices:1.0
```

`docker build` reads the Dockerfile in the current folder (the `.`) and makes an image, named with a **tag** (`1.0`, a version label). `docker run` starts a container from it. `-d` runs it in the background, and `-p 8080:5000` connects port 8080 on your laptop to port 5000 inside the container, which has its own network. Open `http://localhost:8080/prices` and you get the price list.

To share an image, you push it to a **registry**, a store for images. Docker Hub is Docker's own public registry, and the one Docker uses by default; each cloud has its own too, such as Amazon ECR. Anyone with Docker can then pull it by name and tag and run it.

One catch: Esi's Mac has an Apple chip, so a plain `docker build` on it makes an `arm64` image, and Yaw's Intel laptop can't run that natively. So she logs in to Docker Hub and builds for both chips in one go, pushing the result:

```bash
docker login
docker buildx build --platform linux/amd64,linux/arm64 -t <your-docker-id>/market-prices:1.0 --push .
```

Now `docker run -d -p 8080:5000 <your-docker-id>/market-prices:1.0` works on Yaw's laptop, and Docker picks the right version for his chip.

## Don't fix a running container

Say the live app real users see (**production**) is showing the wrong price for yam. You could open a **shell** (a command line) inside the running container and change the number in `app.py`. But the change lives only in that one container. When it's removed and replaced, say on a new server or with the next release, the wrong price is back, because the image never had the fix. Containers are **ephemeral**: throw one away and whatever was written inside it goes with it.

The habit instead is **immutable infrastructure**: you never change what's running. You fix the code, build a new image with a new tag (`market-prices:1.1`), and replace the old container with one from the new image. If the new version misbehaves, you start the `1.0` image again.

The same goes for data. Anything that must outlive a container, like the prices themselves once they change every day, goes in a database or a **volume**, which is storage Docker keeps outside the container and attaches at a folder path. That keeps the container itself [stateless](../02-scale-and-failure/01-scalability-elasticity-fault-tolerance.md).

## In the course

We met Docker in Lab 0, before week 1, and the week 3 lecture and slides compared VMs with containers. In Lab 0 each of us built an image holding a small web page, then we swapped repositories with a partner and built each other's images with no changes. In Lab 3 each team packaged a small farmer-profile API in a container, pushed the image to Docker Hub and pulled it onto a second machine, such as their Lab 2 VM, to prove it ran somewhere else. The last part of that lab ran the image on Kubernetes, which the [next lesson](02-kubernetes-basics.md) covers.

The three prosits were a platform for smallholder farmers, telehealth for rural clinics, and a smart-city system for Accra. Here is one thing each group did with containers.

- Group 1 ran their telehealth system on an AWS Graviton server, which has an ARM processor, so their pipeline (their automatic build-and-deploy steps) builds every image for `arm64`, on GitHub's ARM build machines, with no slow emulation. Each image is tagged with the ID of the code commit it came from, and their registry (Amazon ECR) won't let a tag be reused, so one tag always means the same image. [Group 1's telehealth repo](https://github.com/ASU-MICS-2028/cc-group-1-prosit-2)
- Group 2's work on the farmer platform isn't public. For their smart-city system they built one backend image and started it three times with different commands: once to create the database tables, once to take in sensor readings, and once as the API. [Group 2's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-2-prosit-3)
- Group 3's smart-city image runs as a non-root user and sets aside a `/data` folder for their sensor bridge (the program that passes sensor readings into their database). There it keeps a spool file, where readings wait if the database is down. A comment in their Dockerfile says to mount a volume there, so the readings survive a restart. [Group 3's smart-city repo](https://github.com/ASU-MICS-2028/cc-group-3-prosit-3)

## Revision

**Key points**

- "Works on my machine" happens because the app depends on things around the code: the OS, the language version, libraries and settings.
- A virtual machine carries a whole OS. It isolates well, but it's large and slow to start.
- A container carries only the app and its libraries and shares the host's kernel, so it starts in about a second and is far smaller.
- An image is the read-only package; a container is a running copy of it. One image can run as many containers.
- A Dockerfile builds an image in layers. Put what changes least, like installing libraries, before what changes most, your code.
- Don't patch a running container. Build a new image with a new tag and replace it. Keep data in a database or a volume.

**Definitions**

- **Virtual machine (VM)**: a software computer with its own OS, running on a share of a real machine.
- **Hypervisor**: the software that splits a physical machine into VMs and keeps them apart.
- **Kernel**: the core of an OS that is always running and manages memory, the processor and devices.
- **Container**: a walled-off process that carries an app and its libraries and shares the host's kernel.
- **Image**: a read-only package of an app, its libraries and its start-up command, used to start containers.
- **Dockerfile**: a text file of instructions that builds an image, one layer per step.
- **Registry**: a store where images are pushed and pulled, such as Docker Hub or Amazon ECR.
- **Immutable infrastructure**: never changing what's running; replacing it with a new version instead.
- **Volume**: storage kept outside a container and attached to it, so its data outlives the container.

**Practice questions**

1. A bank wants to run software for two separate client companies on the same physical server. The companies don't trust each other, and one of them needs Windows. Should the bank use containers or VMs, and why?

    ??? note "Answer"
        VMs. Containers share the host's kernel, so a flaw in it could let one company's container reach the other's. Each VM has its own OS and kernel, a stronger wall. And a Linux container can't run Windows software, while a VM can run Windows.

2. A teammate's Dockerfile for a Go program starts with `FROM golang:1.23`, then `COPY . .`, then `RUN go mod download` to fetch the libraries. Every build fetches all the libraries again, even when they change one line of code. What's wrong, and how would you fix it?

    ??? note "Answer"
        `COPY . .` copies all the code before the libraries are fetched, so any code change makes that layer new and Docker has to run `go mod download` again. Copy only the files that list the libraries first (`COPY go.mod go.sum ./`), run `go mod download`, and copy the rest of the code after. Then a code change reuses the saved download layer.

3. Esi builds the price app on her Apple-chip Mac with a plain `docker build`, pushes it, and the team's cloud server, which has an Intel chip, refuses to run it (or runs it very slowly). What happened, and what should she do?

    ??? note "Answer"
        A container runs straight on the host's processor, so her image was built for `arm64` and the server needs `amd64`. Without emulation it won't run; with emulation it runs slowly. She should build for both chips with `docker buildx build --platform linux/amd64,linux/arm64 ... --push`, so each machine pulls the version that matches its chip.

## Further reading

- [What is a container?](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-container/), Docker's own short explanation, with a hands-on exercise
- [Docker build cache](https://docs.docker.com/build/cache/), why the order of steps in a Dockerfile changes how fast it builds
- [Multi-platform builds](https://docs.docker.com/build/building/multi-platform/), building one image for both Intel and ARM chips
- [What is a virtual machine?](https://azure.microsoft.com/en-us/resources/cloud-computing-dictionary/what-is-a-virtual-machine), Microsoft's plain-language page on VMs and hypervisors

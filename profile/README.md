<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="logo-dark.png">
    <img src="logo.png" alt="NanoFaaS" width="360">
  </picture>
</p>

<p align="center">
  <b>A minimal, modular Function-as-a-Service control plane.</b><br>
  Kubernetes · Docker · containerd/crun · GraalVM native · MIT
</p>

<p align="center">
  <a href="https://nanofaas.github.io">Website</a> ·
  <a href="https://nanofaas.github.io/#quick-start">Quick start</a> ·
  <a href="https://github.com/Nanofaas/nanofaas-control-plane-java/tree/main/docs">Java docs</a> ·
  <a href="https://github.com/Nanofaas/nanofaas-control-plane-rust#readme">Rust docs</a> ·
  <a href="https://nanofaas.github.io/#recipes">Build your own NanoFaaS</a>
</p>

NanoFaaS registers, deploys and invokes containerized functions on Kubernetes or on a single host.
Choose a Java or Rust control plane and select the modules you need at build time.
Both implementations support queueing, autoscaling, concurrency control and offloading.

NanoFaaS is developed at the [DatAI](https://unimib-datai.github.io/datai-website/) lab of the
[Department of Informatics, Systems and Communication (DISCo)](https://www.disco.unimib.it/en),
[University of Milano-Bicocca](https://www.unimib.it/).

### The platform

- [**Java control plane**](https://github.com/Nanofaas/nanofaas-control-plane-java) and CLI
- [**Rust control plane**](https://github.com/Nanofaas/nanofaas-control-plane-rust) and CLI
- [**Function SDKs**](https://github.com/Nanofaas/nanofaas-sdks) for Java, Python, Go, JavaScript and Rust, plus the `fn-init` scaffolding tool
- [**Function catalog**](https://github.com/Nanofaas/nanofaas-functions) with example functions and services
- [**Platform candidate**](https://github.com/Nanofaas/nanofaas-platform/tree/main) with pinned component revisions, recipes, Helm and Compose
- [**Gradle plugin**](https://github.com/Nanofaas/nanofaas-gradle-plugin) for building recipes
- [**NanoLab**](https://github.com/Nanofaas/nanolab) for operations and end-to-end testing

### Building blocks

- [**containerd-java**](https://github.com/Nanofaas/containerd-java): Java client for containerd's native gRPC API, with no Docker, `ctr` or CRI in between
- [**libcni-java**](https://github.com/Nanofaas/libcni-java): Java port of libcni for invoking CNI plugins
- [**sonata**](https://github.com/Nanofaas/sonata): small, dependency-free workflow engine for Python

### Infrastructure SDKs

[multipass-vm-sdk](https://github.com/Nanofaas/multipass-vm-sdk) ·
[proxmox-vm-sdk](https://github.com/Nanofaas/proxmox-vm-sdk) ·
[azure-vm-sdk](https://github.com/Nanofaas/azure-vm-sdk) ·
[subprocess-toolkit](https://github.com/Nanofaas/subprocess-toolkit)

### Built with NanoFaaS

- [**weekpantry**](https://github.com/Nanofaas/weekpantry): recipe book, meal planner and shopping list running on k3s

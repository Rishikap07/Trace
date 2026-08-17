FROM jenkins/jenkins:lts

USER root
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

RUN dd if=/dev/zero of=/var/cache/jenkins_precache_01.bin bs=1M count=1024
RUN dd if=/dev/zero of=/var/cache/jenkins_precache_02.bin bs=1M count=1024

USER jenkins
ENV JAVA_OPTS="-Xmx16g -Xms8g"
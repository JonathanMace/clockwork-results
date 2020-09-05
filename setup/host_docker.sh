#!/bin/bash
TAG=clockworkosdi2020ae/clockwork:latest
LTAG=clockwork:local

if [ "$(docker images -q |grep d163d04f5b29)" = "" ] ; then

	echo "Provide login details to Docker Hub to access private repo"
	docker login || exit 1

	echo "Retrieving Clockwork container... This is large so please be patientt"
	docker pull ${TAG} || exit 1

	echo "Download complete"

else 
	echo "Clockwork image already exists."
fi

echo "Adding SSH keys to environment ..."
docker build -t ${LTAG} .

echo "Booting Clockwork environment within Docker..."
mkdir -p $(pwd)/logs
# sudo docker run --gpus all -v $(pwd)/logs:/logs --ulimit memlock=-1:-1 --ulimit rtprio=-1:-1 --cap-add=SYS_ADMIN --security-opt seccomp=unconfined --net host -d $TAG
sudo docker run --gpus all -v $(pwd)/logs:/logs --ulimit memlock=-1:-1 --ulimit rtprio=-1:-1  -p 2200:22 -p 12345:12345 -p 12346:12346 -d $LTAG


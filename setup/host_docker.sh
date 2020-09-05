#!/bin/bash
TAG=clockworkosdi2020ae/clockwork:latest
LTAG=clockwork:local

if [ "$(docker images -q |grep bccf8febe4)" = "" ] ; then

	echo "Provide login details to Docker Hub to access private repo"
	docker login || exit 1

	echo "Retrieving Clockwork container... Please use the Docker Hub credentials provided"
	docker pull ${TAG} || exit 1

	echo "Download complete"

else 
	echo "Clockwork image already exists."
fi

echo "Adding SSH keys to environment ..."
docker build -t ${LTAG} .

echo "Booting Clockwork environment within Docker... (mounting Azure trace and precompiled models if they have been downloaded)"
mkdir -p $(pwd)/logs
mkdir -p $(pwd)/azure_functions
mkdir -p $(pwd)/clockwork-modelzoo-volta
sudo docker run --gpus all -v $(pwd)/azure_functions:/azure_functions -v $(pwd)/clockwork-modelzoo-volta:/clockwork-modelzoo-volta $(pwd)/logs:/logs -v --ulimit memlock=-1:-1 --ulimit rtprio=-1:-1  -p 2200:22 -p 12345:12345 -p 12346:12346 -d $LTAG


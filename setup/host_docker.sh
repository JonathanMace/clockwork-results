#!/bin/bash
TAG=clockworkosdi2020ae/clockwork:latest
LTAG=clockwork:local
BASEDIR=~/ # To allow .ssh folder to be included

if [ "$(sudo docker images -q |grep 662d5a1d4d1b)" = "" -o "$1" == "-f" ] ; then

	echo "Provide login details to Docker Hub to access private repo"
	sudo docker login || exit 1

	echo "Retrieving Clockwork container... Please use the Docker Hub credentials provided"
	sudo docker pull ${TAG} || exit 1

	echo "Download complete"

	echo "Adding SSH keys to the environment ..."
	sudo docker build -f $BASEDIR/clockwork-results/setup/Dockerfile -t ${LTAG} $BASEDIR || exit 1

else 
	echo "Clockwork image already exists."
fi


echo "Booting Clockwork environment within Docker... (mounting Azure trace and precompiled models if they have been downloaded)"
mkdir -p $BASEDIR/logs
mkdir -p $BASEDIR/azure-functions
mkdir -p $BASEDIR/clockwork-modelzoo-volta
MOUNTS="-v $BASEDIR/azure-functions:/azure-functions -v $BASEDIR/clockwork-modelzoo-volta:/clockwork-modelzoo-volta -v $BASEDIR/logs:/logs"
nvidia-smi 2>&1>/dev/null && HASGPU="--gpus all" || HASGPU=""
sudo docker run $HASGPU $MOUNTS --ulimit memlock=-1:-1 --ulimit rtprio=-1:-1  -p 2200:22 -p 12345:12345 -p 12346:12346 -d $LTAG && \
echo "Success. You can now be able to enter the environment through 'ssh -p 2200 clockwork@localhost' if your key was in .ssh/authorized_keys"


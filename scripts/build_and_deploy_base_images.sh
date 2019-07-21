docker-compose -f ./docker/build.amd64.alpine.yml
docker-compose -f ./docker/build.raspberrypi3.alpine.yml
docker login
docker push carboncoop/intel-nuc-alpine-hems-ha-build
docker push carboncoop/raspberrypi3-alpine-hems-ha-build

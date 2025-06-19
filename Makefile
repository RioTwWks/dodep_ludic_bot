run:
	docker run -it -d --env-file .env --restart=unless-stopped --name dodep_bot dodep_bot_image
stop:
	docker stop dodep_bot
attach:
	docker attach dodep_bot
dell:
	docker rm dodep_bot

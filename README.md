# DEMO TEST
...and how to make it work

Step 1: Run "python manage.py makemigrations" & "python manage.py migrate" if you haven't already.
Step 2: Run "python manage.py seed_demo". This will fill the database with a fake patient, provider, test, and route. This setup file is stored in core/management/commands/seed_demo.py - please fiddle with it to suit your needs!
Step 3: Run "python manage.py runserver".
Step 4: Open 127.0.0.1:8000/ in your web browser of choice. You may then take the demo test!

## Notes:
The demo_map.png and demo_route.png are the same image since I don't have a transparent png of the route to overlay on the map. It doesn't make much of a difference, but it's just two images of the completed map overlaid on top of one another.

I've commented out a few lines of code that (I think) have been rendered redundant or obsolete over many iterations. I'm not confident enough to delete them though, so if you see something bugging out, start there.

## Adding and testing your maps 
Step1: Put your 1920x1080 image, with both map and route in 1 image, in media/maps
Step2: Add your map data in core/management/commands/fixture.py, using the first 2 maps as a guide. I Decided to create 1 provider with 2 patients, each with 1 of my tests. I thought this was a good starting point for creating our fake data, but we can always change it in the future.
Step3: Run "python manage.py makemigrations" & "python manage.py migrate"
Step4: run "python manage.py fixture" to fill the database
Step5: Run "python manage.py runserver".
step5: Open 127.0.0.1:8000/test/(test_id) in your browser to run your test and check everything is working.
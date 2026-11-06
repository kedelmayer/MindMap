## Adding and testing your maps 
Step1: Put your 1920x1080 image, with both map and route in 1 image, in media/maps
Step2: Add your map data in core/management/commands/fixture.py, using the first 2 maps as a guide. I Decided to create 1 provider with 2 patients, each with 1 of my tests. I thought this was a good starting point for creating our fake data, but we can always change it in the future.
Step3: Run "python manage.py makemigrations" & "python manage.py migrate"
Step4: run "python manage.py fixture" to fill the database
Step5: Run "python manage.py runserver".
step5: Open 127.0.0.1:8000/test/(test_id) in your browser to run your test and check everything is working.
This is the Driver Phenotypes Project, where we will be classifying driving simulator participants into phenotypes based on the data retrieved from the simulation. Our data folder will not be provided in this repository, however the data folder should be placed at the same level as main.py and it should be structured as follows.

Data/
|--Study_Name/
   |--Participant_ID/
      |--Drive.plt files
   

## Run in just the CLI

1. Put the drive files in `data/FPP/<participant>/` inside this folder.
2. `pip install -r requirements.txt`
3. `python3 main.py`
4. Follow instructions in terminal

## Run the web app

1. Put the drive files in `data/FPP/<participant>/` inside this folder.
2. `pip install -r requirements.txt`
3. `python3 app.py`
4. Open http://localhost:5001

The first load takes about 20 seconds while it clusters all participants.

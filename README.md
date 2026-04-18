# Auto-Video-Engine
An automated Proof of Concept program that takes reddit stories and turns them into short videos for YouTube or TikTok.

Examples can be found here:
https://www.youtube.com/playlist?list=PLZAnljj_DoLVXf0sSDrYxGx6muQF8NayX

Important stps needed in order to run this program properly.
1. pip install google-cloud-texttospeech
2. pip install comtypes
3. Code must be executed as admin on Windows and this is the pipeline I used:
    1. open powershell as admin
    2. cd the project folder
    3. run this command - set-executionpolicy remotesigned
    4. Press "A"
    5. next create an environment for the python script to run in using this command - `python3 -m venv {name of folder}`. This will create a folder where the python environment will be held.
    6. Activate the environment by using this command while being cd'd into the project folder -  `.\{name of folder}\Scripts\Activate.ps1`
    7. Now the environment is active and you will know becuase to the left of the execution process it will be green with {name of folder}.
    8. Now you can run - `python SpeechGeneration.py` - and the script will execute.
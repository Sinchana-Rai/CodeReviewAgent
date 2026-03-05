# Welcome to Zero To Sixty
***


## Task
Goal of this project is to implement an AI agent capable of reviewing code, identifying inefficiencies, and generating summary.

## Description
This project implements an AI agent capable of reviewing code, identifying inefficiencies, and generating summary. The project uses Google Gemini API to analyze the code snippet provided and analyses the code for errors and bugs, inefficient logic or redundant code , security vulnerabilities. The analysis is then saved in a google doc file.

## Installation
Install dependencies- 
pip install -r requirements.txt

## Setup
1. Copy `.env.example` to `.env`
2. Fill in your own API keys and values
3. Add your own `service_account.json` to the `docs/` folder

## Usage
Execute the project in 2 ways: 
1. Run the command in terminal - python zero_to_sixty.py
   Then provide the code snippet and hit enter
2. Run the command in terminal - python zero_to_sixty.py my_code.py 
   ( Here my_code.py file contains the code snippet to be reviewed ) 
3. Run the command in terminal - 
   python zero_to_sixty.py my_code.py --docs 
   OR 
   python zero_to_sixty.py --docs 
   This will save the analysis details of the code to a google doc file

### The Core Team


<span><i>Made at <a href='https://qwasar.io'>Qwasar SV -- Software Engineering School</a></i></span>
<span><img alt='Qwasar SV -- Software Engineering School's Logo' src='https://storage.googleapis.com/qwasar-public/qwasar-logo_50x50.png' width='20px' /></span>

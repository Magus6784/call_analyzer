Call Analyzer

Description

This project downloads audio files from a Google Drive folder, transcribes them using Whisper, and saves the transcripts. It is designed to analyze customer-operator calls for further processing with NLP.

Features

Download audio files from Google Drive. Automatic transcription using Whisper (small or medium model). Saves transcripts in the transcripts folder. Skips files that have already been processed. Progress indication for all audio files.

Requirements
faster-whisper==1.0.3
tqdm==4.66.4
requests==2.32.3
torch>=2.0.0
numpy>=1.24.0


You can install them with:

pip install -r requirements.txt


Optional: For higher-quality transcription, you can switch the model to "large" in file calls_transcribe.py string 9

Usage

Run everything from main.py:

python main.py

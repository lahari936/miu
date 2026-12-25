$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$reader = New-Object System.Speech.Synthesis.SpeechSynthesizer
$reader.SetOutputToWaveFile("$pwd\sample.wav")
$reader.Speak('Remember to send the project report tomorrow morning.')
$reader.Dispose()
@('{"path":"sample.wav","language":"en"}','{"path":"sample.wav","language":"en"}') | python -E -P speech.py base offline

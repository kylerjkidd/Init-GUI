# Init-GUI

Desktop control panel and step sequencer for the [Init hybrid synthesizer](https://github.com/kylerjkidd/Init-Hybrid-Synthesizer), written in Python.

![Synthesizer tab](images/synthesizer-tab.png)

- **Every parameter on one screen:** oscillators, filter, LFO, envelope, VCA, FM, and mixer.
- **Auto connect:** scans the serial ports and finds the synth by asking each one for its serial number.
- **Presets:** save to and load from the slots on the device, or read back its current settings.
- **Step sequencer:** 4, 8, or 16 steps, with one or two rows and adjustable tempo.

![Sequencer tab](images/sequencer-tab.png)

## Run it

```
pip install -r requirements.txt
python src/main.py
```

Developed on Windows. The interface opens without a synth connected, so you can look around.

## License

MIT

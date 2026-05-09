# Stress Calculator

A desktop stress-monitoring calculator built with Python and Tkinter. It accepts heart-rate and EDA readings, estimates a stress index using a stochastic model, and plots the current reading against a probability distribution.

## Files

- `Rp.py` - main app version using `pywhatkit` for WhatsApp alerts.
- `Phase1.py` - alternate app version using browser automation for WhatsApp alerts.
- `requirements.txt` - Python dependencies.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Optional: set the WhatsApp alert phone number before running `Rp.py`.

```bash
set STRESS_ALERT_PHONE=+91XXXXXXXXXX
```

4. Run the app:

```bash
python Rp.py
```

## Notes

The app tries to load heart-rate and EDA CSV files from local paths in the script. If those files are unavailable, it falls back to manual calibration values.

`PyWhatKit_DB.txt` is intentionally ignored because it can contain phone numbers and alert history.

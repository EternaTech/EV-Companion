# 🔋 EV Companion

**Live app:** https://ev-companion-i8ljnhmygk7w3277hjv9d4.streamlit.app/


By Rohan Thakur

Estimates an electric vehicle's energy consumption (**Wh/km**) for a trip from the weather, speed and driving pattern, and shows the battery use. Built on real driving data.

<img width="1207" height="698" alt="image" src="https://github.com/user-attachments/assets/047d67df-cb60-4a63-85dd-69de87507421" />
Dataset: *BEV energy dynamics dataset* by M. Yasko, A. Moussa, F. Tian, H. Kazmi, J. Driesen and W. Martinez (KU Leuven / EnergyVille).


## How it works

Enter the outside temperature, average speed, share of time nearly stopped, trip distance and vehicle. Click **Predict** to get consumption in Wh/km, trip energy in kWh and the share of your battery used. A chart shows how consumption changes as you move each input.

## Data

[KU Leuven BEV energy dynamics dataset](https://rdr.kuleuven.be/dataset.xhtml?persistentId=doi%3A10.48804%2F8KPDTW), DOI [10.48804/8KPDTW](https://doi.org/10.48804/8KPDTW), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Paper: M. Yasko, A. Moussa, F. Tian, H. Kazmi, J. Driesen, W. Martinez, *Unveiling Energy Dynamics of Battery Electric Vehicles Using High-Resolution Data*.

I used only the 1,396 driving sessions (two vehicles, May 2024 to May 2025) and summarised each into one trip. The authors do not endorse this project. The dataset itself is not included here.

## Method

- **Target:** net battery energy (discharge minus regeneration) divided by odometer distance, checked against a second calculation from battery voltage and current.
- **Cleaning:** kept trips of 5 km or more with a valid target where the two calculations agree within 2%: **602 of 1,396 trips**.
- **Inputs:** average speed, share of time below 5 km/h, outside temperature, distance, vehicle. Anything derived from the target (current, voltage, charge level, energy counters) is excluded.
- **Validation:** 5-fold cross-validation grouped by date, so no day appears in both training and testing.

## Results

| Model | Average error (MAE, Wh/km) |
|---|---|
| Mean baseline | 21.8 |
| Linear Regression | 16.0 |
| Gradient Boosting | 14.6 |
| **Random Forest** (used) | **14.1** |

Temperature is the strongest input. Consumption is highest in the cold and levels off above about 20 °C.

## Limitations

- Trained on two vehicles. A test of training on one and predicting the other was mixed, so estimates for other cars are rough.
- Explains about half of the variation between trips. Elevation, wind and driving style are not measured.
- Least precise in the cold: average error about 18.5 Wh/km below 5 °C against about 12 in warm weather.
- The ±14 Wh/km shown is an average error, not a guaranteed range.

## Run it

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Files

```
app.py                  Streamlit app
ev_model.joblib         trained model
model_data.csv          602-trip training table
ev_energy_model.ipynb   data processing and modelling
requirements.txt
```

## Licence

Code: MIT, © 2026 Rohan Thakur (see `LICENSE`). Data: CC BY 4.0, by the original authors.

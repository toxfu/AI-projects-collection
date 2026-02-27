import streamlit as st
import polars as pl
import pickle
import numpy as np


diseases = pl.read_csv('dataset/disease.csv')
empty_data = pl.read_csv("dataset/empty_data.csv")
empty_dict = empty_data.to_dict(as_series=False)

df_severity = pl.read_csv('dataset/Symptom-severity.csv')
severity_dict = df_severity.to_dict(as_series=False)
severity_dict = dict(df_severity.select("Symptom", "weight").iter_rows())

def patient_symptoms_to_predict(symptoms_dict, symptoms_list):
    for key in symptoms_dict:
        symptoms_dict[key] = 1 if key in symptoms_list else 0
    return np.array(list(symptoms_dict.values())).reshape(1, -1)

def symptoms_severity(symptoms):
    severity = 0
    for symptom in symptoms:
        severity += severity_dict[symptom]
    return severity


def add_predictions():
    model = pickle.load(open("model/model.pkl", "rb"))
    with st.form("Prognosis"):
        st.write("Prognosis")
        patient_symptoms = st.text_input("Write your symptoms separated by commas")
        patient_symptoms = patient_symptoms.split(',')
        patient_symptoms = [symptom.replace(' ', '') for symptom in patient_symptoms]
        list_to_predict = patient_symptoms_to_predict(empty_dict, patient_symptoms)

        submitted = st.form_submit_button("Predict")
        if submitted:
            show_severity = symptoms_severity(patient_symptoms)
            prediction = model.predict(list_to_predict)
            st.write(f"Prognosis: {diseases['disease'][prediction][0]}")
            st.write(f"Symptom's severity {show_severity}")
            return prediction


def main():
    st.set_page_config(
        page_title='Medicine Recommendation System',
        page_icon='👩‍⚕️'
    )
    #* To add custom CSS
    with open("assets/style.css") as f:
        st.markdown("<style>{}</style>".format(f.read()), unsafe_allow_html=True)

    with st.container():
        st.title('Diseases Diagnostic Tool')
        st.write('This tool is designed to help diagnose diseases.')

    diagnosis = add_predictions()
    st.divider()
    col1, col2, col3 = st.columns([1, 1, 1])
    st.divider()
    col4, col5 = st.columns([1, 1])

    if diagnosis is not None:
        with col1:
            st.write('Description')
            st.write(f"{diseases['Description'][diagnosis][0]}")
        with col2:
            st.write('Diet')
            st.write(f"{diseases['Diet'][diagnosis][0]}")
        with col3:
            st.write('Medication')
            st.write(f"{diseases['Medication'][diagnosis][0]}")
        with col4:
            st.write('Precautions')
            st.write(f"{diseases['Precautions'][diagnosis][0]}")
        with col5:
            st.write('Workouts')
            st.write(f"{diseases['workouts'][diagnosis][0]}")


if __name__ == '__main__':
    main()
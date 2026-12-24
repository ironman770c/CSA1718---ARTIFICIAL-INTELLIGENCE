symptom(flu, fever).
symptom(flu, cough).
symptom(cold, cough).
symptom(cold, sneezing).
symptom(allergy, sneezing).
symptom(allergy, itchy_eyes).

possible_disease(Disease, Symptom) :-
    symptom(Disease, Symptom).

% Query: ?- possible_disease(Disease, cough).
% This is a simple educational rule base, not a medical diagnosis.

diet(fever, [water, soup, fruits]).
diet(cold, [warm_water, soup, ginger]).
diet(diabetes, [vegetables, whole_grains, pulses]).
diet(anemia, [spinach, beans, dates]).

suggest_diet(Disease) :-
    diet(Disease, Foods),
    write('Suggested foods: '),
    write(Foods).

% Query: ?- suggest_diet(fever).
% Educational example only; not medical advice.

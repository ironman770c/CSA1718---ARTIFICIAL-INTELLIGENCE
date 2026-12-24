fact(raining).
fact(has_umbrella).

rule(wet_ground) :- fact(raining).
rule(stay_dry) :- fact(has_umbrella), rule(raining).

derived(wet_ground) :- rule(wet_ground).
derived(stay_dry) :- fact(has_umbrella), fact(raining).

% Query: ?- derived(wet_ground).
% Query: ?- derived(stay_dry).

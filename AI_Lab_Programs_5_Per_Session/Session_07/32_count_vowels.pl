vowel(a).
vowel(e).
vowel(i).
vowel(o).
vowel(u).

count_vowels([], 0).
count_vowels([H|T], Count) :-
    (vowel(H) -> count_vowels(T, Rest), Count is Rest + 1
    ; count_vowels(T, Count)).

% Query: ?- atom_chars('artificial intelligence', Chars), count_vowels(Chars, N).

"""
The functions for the word game generator.

Author: Chris Cusack
Date: 2026-08-09
"""
import numpy as np
import json
import re
from collections import Counter
import time

def load_weighted_alphabet():
    """
    Returns a dictionary of possible letters as keys and score values of the letters as values.

    Also includes a wildcard character "*" with a value of 0.

    Example: weighted_letters["*"] returns 0
    Example: weighted_letters["a"] returns 1

    Parameters: None
    """
    weighted_letters = {}
    with open('./weighted_alphabet.json', encoding="utf-8") as weighted_alphabet_file:
        weighted_letters = weighted_alphabet_file.read()
    return json.loads(weighted_letters)

def randomizer_letter_array(word_length=0):
    """
    Returns an array of random letters of length word_length.  The letters are chosen from the alphabet a-z.

    Example: randomizer_letter_array(5) returns an array of 5 random letters.

    Parameter word_length: The number of letters to generate
    Precondition: word_length is a non-negative integer
    """
    alphabets = list("abcdefghijklmnopqrstuvwxyz")
    np_alphabet = np.array(alphabets, dtype="|U1")
    np_letters = np.random.choice(np_alphabet, [1, word_length])
    return np_letters[0]

def load_dictionary():
    """
    Returns a list of all words in the dictionary.

    Example: load_dictionary() returns a list of words from the dictionary file.

    Parameters: None
    """
    dictionary_content = ""
    with open('./macos_words_web2.txt', encoding="utf-8") as dictionary_file:
        dictionary_content = dictionary_file.read()
    dictionary_content = dictionary_content.lower()
    return dictionary_content.split('\n')


def match_words_list(letters, words_list):
    """
    Returns a list of words from words_list that can be formed using the letters in letters.

    Example: match_words_list(['a', 'b', 'c'], ['abc', 'def']) returns ['abc']
    Example: match_words_list(['a', 'b', 'c'], ['def', 'ghi']) returns []

    Parameter letters: The list of letters to check against
    Precondition: letters is a list of single-character strings

    Parameter words_list: The list of words to check against
    Precondition: words_list is a list of strings
    """
    unique_letters, counted = np.unique(letters, return_counts=True)
    unique_letters_dict = {}
    for i in range(len(unique_letters)):
        unique_letters_dict[unique_letters[i]] = counted[i]
    matching_words_list = []
    for word in words_list:
        word_matches = True
        for letter in word:
            if letter not in letters:
                word_matches = False
            elif word.count(letter) > unique_letters_dict[letter]:
                word_matches = False
        if word != "" and len(word) > 1 and word_matches:
            matching_words_list.append(word)
            #print(word + " matches")
    return matching_words_list

def prioritize_matching_words(matching_words_list, weighted_alphabet):
    """
    Returns a dictionary of words from matching_words_list with their corresponding scores.

    Example: match_words_list(['abc', 'def'], weighted_alphabet) returns {'abc': 3, 'def': 3} if each letter has a score of 1.

    Parameter matching_words_list: The list of words to prioritize
    Precondition: matching_words_list is a list of strings

    Parameter weighted_alphabet: A dictionary of letters and their corresponding scores
    Precondition: weighted_alphabet is a dictionary with single-character strings as keys and integers as values
    """
    prioritzed_matching_words = {}
    try:
        for word in matching_words_list:
            #print("matching...'" + str(word)+ "'.")
            letter_value = 0
            
            for letter in word:
                #print(letter,str(int(weighted_alphabet[letter])))
                letter_value = letter_value + int(weighted_alphabet[letter])
            #print(letter_value)
            prioritzed_matching_words[word] = letter_value
            #print(len(prioritize_matching_words))
    except Exception as word_exception:
        print("ERROR PRIORITIZING MATCHING WORDS: " + str(word_exception))
    return dict(sorted(prioritzed_matching_words.items(), key=lambda item: item[1], reverse=True))

def test_regex(pattern_string, word):
    """
    Returns True if word is matched in regex by pattern_string.

    Example: Pattern: ^[a-z]?[a][a-z]?[a-z]?[a-z]?[a-z]?[a-z]?\Z, Word: zygocactus, Matched: False
    Example: Pattern: ^['a', 'm', 'l', 'y', 'l', 'l']?[a]['a', 'm', 'l', 'y', 'l', 'l']?['a', 'm', 'l', 'y', 'l', 'l']?['a', 'm', 'l', 'y', 'l', 'l']?['a', 'm', 'l', 'y', 'l', 'l']?['a', 'm', 'l', 'y', 'l', 'l']?\Z, Word: ally, Matched: True

    Parameter pattern_string: The string represengin the regex pattern
    Precondition: pattern_string is a string (possibly empty)

    Parameter word: The string representing the word to evaluate in a possible regex match
    Precondition:  word is a string whose length is a non-negative integer
    """
    pattern = re.compile(r'{}'.format(pattern_string))
    matches = pattern.finditer(word)
    matched = False
    for match_number, match in enumerate(matches, start=1):
        matched = True
    return matched

def regex_match_word_list(pattern_string, matching_words_list):
    """
    Returns a list of words from matching_words_list that match the regex pattern.

    Example: regex_match_word_list(r'^[a-z]?[a][a-z]?[a-z]?[a-z]?[a-z]?[a-z]?\Z', ['abc', 'def']) returns ['abc']
    Example: regex_match_word_list(r'^[a-z]?[a][a-z]?[a-z]?[a-z]?[a-z]?[a-z]?\Z', ['def', 'ghi']) returns []

    Parameter pattern_string: The string representing the regex pattern
    Precondition: pattern_string is a string (possibly empty)

    Parameter matching_words_list: The list of words to check against the regex pattern
    Precondition: matching_words_list is a list of strings
    """
    filtered_word_list = []
    for word in matching_words_list:
        matched = test_regex(pattern_string, word)
        #print("Pattern: " + pattern_string + ", Word: " + word + ", Matched: " + str(matched))
        if matched and word not in filtered_word_list:
            filtered_word_list.append(word)
    return filtered_word_list

def word_score(word):
    """
    Returns the score of a word based on the weighted alphabet.

    Example: word_score('abc') returns 3 if each letter has a score of 1.

    Parameter word: The string representing the word to score
    Precondition: word is a string whose length is a non-negative integer
    """
    score = 0
    weighted_alphabet = load_weighted_alphabet()
    for letter in word:
        score = score + weighted_alphabet[letter]
    return score

def multiplier_word_score(word_array, multiplier_mask, visual_mask, playable_letters):
    '''
    Returns the score of a word based on the weighted alphabet and multiplier mask.
    
    Example: multiplier_word_score(['s', 'a', 'a', 'd', ' '], '_ _ 2W _ _', ['', 'a', '', '', ''], 'asdadas') returns 10.
    Example: multiplier_word_score(['s', 'a', 'd', ' ', ' '], '_ _ 2W _ _',['', 'a', '', '', ''], 'asdadas') returns 8.

    Parameter word_array: The array of letters representing the word to score
    Precondition: word_array is a list of single-character strings

    Parameter multiplier_mask: The string representing the multiplier mask
    Precondition: multiplier_mask is a string of space-separated multipliers (e.g., '_', '2W', '3L')

    Parameter visual_mask: The array of letters representing the visual mask
    Precondition: visual_mask is a list of single-character strings

    Parameter playable_letters: The string representing the playable letters
    Precondition: playable_letters is a string of single-character letters
    '''
    #print('Starting multiplier_word_score')
    #print(word_array, multiplier_mask, visual_mask, playable_letters)
    letter_values = []
    letters_list = list(playable_letters)
    score = 0
    weighted_alphabet = load_weighted_alphabet()
    multiplier_mask_mask_array = multiplier_mask.split(' ')
    #print(word_array, multiplier_mask_mask_array, playable_letters)
    #print(len(word_array), len(visual_mask))
    word_multiplier = 1;
    letter_multiplier = 1;
    
    for i in range(len(word_array)):
        letter_multiplier = 1;
        match multiplier_mask_mask_array[i]:
            case '2L':
                letter_multiplier = 2
            case '3L':
                letter_multiplier = 3
            case '2W':
                word_multiplier = 2
            case '3W':
                word_multiplier = 3
        letter_value = weighted_alphabet[word_array[i]]
        #check to see if letter value should be 0 if it was a wildcard
        if "*" in letters_list:
            if word_array[i] in letters_list:
                letters_list.remove(word_array[i])
            elif word_array[i] != visual_mask[i]:
                #dont reduce points if the letter is not in letters list AND is an anchor letter
                letter_value = 0
        letter_values.append(letter_value)
        score = score + letter_multiplier * letter_value

        #print(word_array[i] + " " + mask_array[i] + " letter multiplier = " + str(letter_multiplier) + " weighted value of " + str(weighted_alphabet[word_array[i]]) + " = " + str(letter_multiplier * weighted_alphabet[word_array[i]]))
    #print(word_array, word_multiplier)
    score = score * word_multiplier
    #print("SCORE=" + str(score))
    return score, letter_values


def create_pattern_string(letters, anchor_letters):
    '''
    Returns a regex pattern string based on the letters and anchor letters.
    
    Example: create_pattern_string(['a', 'b', 'c'], ['a', '', '']) returns '^[a]['a', 'b', 'c']?['a', 'b', 'c']?\Z'

    Parameter letters: The array of letters to use in the pattern
    Precondition: letters is a list of single-character strings

    Parameter anchor_letters: The array of anchor letters to use in the pattern
    Precondition: anchor_letters is a list of single-character strings
    '''
    #max_word_length = int(max_length)
    max_word_length = len(anchor_letters)
    #print(max_word_length)
    pattern_string = r"^"
    letters_list = str(letters.tolist())
    wildcard_pattern = '[a-z]'
    not_anchors_list = []
    for anchor_away in anchor_letters:
        if anchor_away == "":
            not_anchors_list.append(True)
        else:
            not_anchors_list.append(False)
    try: 
        for i in range(max_word_length):
            pattern_string_updated = False
            if i < len(anchor_letters):
                if anchor_letters[i] != "":
                    pattern_string += "[" + anchor_letters[i] + "]"
                    pattern_string_updated = True
            
            if not pattern_string_updated:
                if "*" in letters:
                    pattern_string += r"" + wildcard_pattern
                else:
                    pattern_string += r"" + letters_list
                
                #add a question mark if this letter is not bound by an anchor, to signify optional character
                is_anchor_adjacent=False
                
                left_anchor_adjacent = is_left_anchor_adjacent(letters, anchor_letters, i)
                right_anchor_adjacent = is_right_anchor_adjacent(letters, anchor_letters, i)
                
                #if left_anchor_adjacent or right_anchor_adjacent:
                #    is_anchor_adjacent = True
                if not_anchors_list[i] and (not_anchors_list[0:i].count(False) == 0 or not_anchors_list[i:].count(False) == 0) and not is_anchor_adjacent:
                #if this character has no anchor ever before it OR no anchor ever after it and is not anchor adjacent
                    
                    pattern_string += "?"
                
        pattern_string += r"\Z"
    except Exception as create_pattern_string_exception:
        print("ERROR: create_pattern_string: ", create_pattern_string_exception)
        
    #print("Pattern string:", pattern_string)
    return pattern_string

def create_five_letter_pattern_string(letters, colors):
    '''
    Returns a regex pattern string based on the letters and colors for a five-letter word.
    
    Example: create_five_letter_pattern_string(['a', 'b', 'c'], ['g', 'y', 'b']) returns '^[a][^b][^c][^d][^e]\Z'

    Parameter letters: The array of letters to use in the pattern
    Precondition: letters is a list of single-character strings

    Parameter colors: The array of colors to use in the pattern
    Precondition: colors is a list of single-character strings representing colors ('g' for green, 'y' for yellow, 'b' for black)
    '''
    pattern_string = r"^"
    for i in range(5):
        if colors[i] == 'green':
            pattern_string += r"" + "[" + letters[i].lower() + "]"
        elif colors[i] == 'yellow':
            pattern_string += r"" + "[^" + letters[i].lower() + "]"
        else:
            pattern_string += r"" + "[a-z]"
    pattern_string += r"\Z"
    return pattern_string

def is_left_anchor_adjacent(letters, anchor_letters, i):
    '''
    Returns True if the letter at index i in anchor_letters is adjacent to a non-empty anchor letter to its left.

    Example: is_left_anchor_adjacent(['a', 'b', 'c'], ['a', '', '']) returns False
    Example: is_left_anchor_adjacent(['a', 'b', 'c'], ['', '', 'c']) returns True

    Parameter letters: The array of letters to check against
    Precondition: letters is a list of single-character strings

    Parameter anchor_letters: The array of anchor letters to check against
    Precondition: anchor_letters is a list of single-character strings

    Parameter i: The index of the letter in anchor_letters to check for adjacency
    Precondition: i is a non-negative integer less than the length of anchor_letters
    '''
    is_left_adjacent = False
    if i == 0:
        return False
    elif i < len(anchor_letters):
        if anchor_letters[i-1] != "":
            return True
    return is_left_adjacent

def is_right_anchor_adjacent(letters, anchor_letters, i):
    '''
    Returns True if the letter at index i in anchor_letters is adjacent to a non-empty anchor letter to its right.

    Example: is_right_anchor_adjacent(['a', 'b', 'c'], ['a', '', '']) returns True
    Example: is_right_anchor_adjacent(['a', 'b', 'c'], ['', '', 'c']) returns False

    Parameter letters: The array of letters to check against
    Precondition: letters is a list of single-character strings

    Parameter anchor_letters: The array of anchor letters to check against
    Precondition: anchor_letters is a list of single-character strings

    Parameter i: The index of the letter in anchor_letters to check for adjacency
    Precondition: i is a non-negative integer less than the length of anchor_letters
    '''
    is_right_adjacent = False
    if i == len(anchor_letters):
        return False
    elif i < (len(anchor_letters) -1):
        if anchor_letters[i+1] != "":
            return True
    return is_right_adjacent

def filter_for_letters(words, letters):
    '''
    Returns a list of words from words that can be formed using the letters in letters.

    Example: filter_for_letters(['abc', 'def'], ['a', 'b', 'c']) returns ['abc']

    Parameter words: The list of words to filter
    Precondition: words is a list of strings

    Parameter letters: The array of letters to check against
    Precondition: letters is a list of single-character strings
    '''
    filtered_words = []
    max_counts_dict = {}
    unique_letters_key_list = []
    for key in Counter(letters).keys():
        unique_letters_key_list.append(str(key))
    unique_letters_value_list = []
    for value in Counter(letters).values():
        unique_letters_value_list.append(value)
    for k in range(0,len(unique_letters_key_list)):
        max_counts_dict[unique_letters_key_list[k]] = unique_letters_value_list[k]
    print(max_counts_dict)

    for word in words:
        word_letters_list = []
        for key in Counter(word).keys():
            word_letters_list.append(str(key))
        word_letters_count = []
        for value in Counter(word).values():
            word_letters_count.append(value)
        add_word = True
        for j in range(len(word_letters_list)):
            if word_letters_list[j] in max_counts_dict.keys():
                if word_letters_count[j] > max_counts_dict[word_letters_list[j]]:
                    add_word = False
        if add_word and word not in filtered_words:
            filtered_words.append(word)

    return filtered_words

def get_letter_count_dict(letters):
    '''
    Returns a dictionary of letters and their counts from the letters array.

    Example: get_letter_count_dict(['a', 'b', 'a']) returns {'a': 2, 'b': 1}

    Parameter letters: The array of letters to count
    Precondition: letters is a list of single-character strings
    '''
    max_counts_dict = {}
    unique_letters_key_list = []
    for key in Counter(letters).keys():
        unique_letters_key_list.append(str(key))
    unique_letters_value_list = []
    for value in Counter(letters).values():
        unique_letters_value_list.append(value)
    for k in range(0,len(unique_letters_key_list)):
        max_counts_dict[unique_letters_key_list[k]] = unique_letters_value_list[k]
    return max_counts_dict

def filter_for_wildcards(words, letters):
    '''
    Returns a list of words from words that can be formed using the letters in letters

    Example: filter_for_wildcards(['abc', 'def'], ['a', 'b', '*']) returns ['abc']

    Parameter words: The list of words to filter
    Precondition: words is a list of strings

    Parameter letters: The array of letters to check against
    Precondition: letters is a list of single-character strings
    '''
    new_words = []
    for word in words:
        max_wildcards = 0
        counts_dict = get_letter_count_dict(letters)
        unknowns = 0
        if "*" in counts_dict.keys():
            max_wildcards = counts_dict["*"]
        sum_total = 0
        word_letter_count = get_letter_count_dict(list(word))
        for letter_key in word_letter_count.keys():
            if letter_key in counts_dict.keys():
                sum_total += (counts_dict[letter_key] - word_letter_count[letter_key])
            else:
                unknowns += word_letter_count[letter_key]
        #print("Sum total = " + str(sum_total))
        if unknowns <= max_wildcards:
            if sum_total - unknowns + max_wildcards > 0:
                new_words.append(word)
                #print(word, sum_total, unknowns, max_wildcards, counts_dict, word_letter_count)
        del counts_dict
    return new_words

def expand_word(word, spaces_array):
    '''
    Returns a new word and an array of letters that fits into the spaces_array.

    Example: expand_word('able', ['','','a','','','']) returns ('able', [' ',' ','a','b','l','e'])

    Parameter word: The string representing the word to expand
    Precondition: word is a string whose length is a non-negative integer

    Parameter spaces_array: The array of spaces to fit the word into
    Precondition: spaces_array is a list of single-character strings (empty strings for spaces)
    '''
    #print()
    #print('word="' + word + '".')
    #print(spaces_array)
    word_length = len(word)
    spaces_length = len(spaces_array)
    fits = True
    fit_array = []
    new_word = []
    for i in range(len(spaces_array)):
        fits = True
        sub_space_array = spaces_array[i:]
        if word_length <= len(sub_space_array):
            for j in range(len(word)):
                if sub_space_array[j] != '':
                    if sub_space_array[j] != word[j]: 
                        fits = False
        else:
            #print('word too big:', word_length, len(sub_space_array))
            fits = False
        fit_array.append(fits)
        if fits:
            for k in range(0,i):
                new_word.append(' ')
            for letter in word:
                new_word.append(letter)
            for l in range(len(new_word),spaces_length):
                new_word.append(' ')
        else: 
            new_word = []

        #final check
        if len(new_word) > spaces_length:
            fits = False
            new_word = []
            #print("the mans too big")
        elif fits:
            #print("==> FINAL CHECK ON " + str(new_word))
            for l in range(spaces_length):
                #print(str(i) + " SPACES ARRAY[" + str(l) + "]: " + spaces_array[l] + " and new_word[" + str(l) + "]:" + new_word[l])
                if spaces_array[l] != '':
                    if new_word[l] != spaces_array[l]:
                        fit = False
                        new_word = []
                        #print("no fitt: ", new_word, word)
                        break
                    else:
                        #print("it fits: ", new_word, spaces_array, spaces_length)
                        return word, new_word
        #print(i, fits, new_word, word)
    return word, new_word

def engage(letters, anchor_letters):
    '''
    Returns a list of words that can be formed using the letters in letters and fit into the anchor_letters.

    Example: engage(['a', 'b', 'c'], ['a', '', '']) returns ['abc']

    Parameter letters: The array of letters to check against
    Precondition: letters is a list of single-character strings

    Parameter anchor_letters: The array of anchor letters to check against
    Precondition: anchor_letters is a list of single-character strings
    '''
    filtered_words = words = []
    #print("engaging...")
    print("Letters: ", letters)
    print("Anchor letters:", anchor_letters)
    pattern_string = create_pattern_string(letters,anchor_letters)
    print("Pattern string: ", pattern_string)
    words_list = load_dictionary()
    test_words = regex_match_word_list(pattern_string, words_list)
    #print("Test words length:", len(test_words))
    for letter in anchor_letters:
        if letter != "":
            letters = np.append(letters,[letter])
    filtered_words = filter_for_letters(test_words,letters)
    if "*" in letters:
        filtered_words = filter_for_wildcards(filtered_words, letters)
    print("filtered words length:", len(filtered_words))
    #print(filtered_words)
    new_word_list = []
    new_word_array_list = []
    for word in filtered_words:
        new_word, new_word_array = expand_word(word, anchor_letters)
        new_word_list.append(str(new_word))
        new_word_array_list.append(new_word_array)
        #print(new_word)
    
    return new_word_list, new_word_array_list

def find_five_letter_word_matches(pattern_string, letters, red_letters):
    '''
    Returns a list of five-letter words that match the regex pattern. 

    Omits words that cannot be formed using the letters in letters or contain letters marked as red (unusable). 
    '''
    lower_case_letters = [letter.lower() for letter in letters]
    lower_red_letters = [letter.lower() for letter in red_letters]
    for x in range(len(lower_case_letters)):
        letter = lower_case_letters[x]
        if letter == "":
            lower_case_letters[x] = "*"
    print("Lower case letters:", lower_case_letters)

    letter_count_dict = get_letter_count_dict(lower_case_letters)
    print("Letter count dict:", letter_count_dict)

    words_list = load_dictionary()
    test_words = regex_match_word_list(pattern_string, words_list)

    matched_words = []
    print("Test words length:", len(test_words))
    for word in test_words:
        #print("Checking word:", word, "against letter count dict:", letter_count_dict)
        
        keep_word = True
        if len(word) != 5:
            keep_word = False

        for key in letter_count_dict.keys():
            if key != "*":
                #print("Checking word:", word, "against letter count dict:", letter_count_dict)
                #print("Word count of key '" + key + "':", word.count(key), "Letter count dict value:", letter_count_dict[key])
                if word.count(key) < letter_count_dict[key]:
                    #print(" ==> DROP WORD: " + word + " because it has fewer '" + key + "' letters than required.")
                    keep_word = False
                    break
        
        temp_letter_count_dict = get_letter_count_dict(list(word))
        wildcard_count = letter_count_dict.get("*", 0)
        for letter in temp_letter_count_dict.keys():
            if letter in letter_count_dict.keys():
                if temp_letter_count_dict[letter] > (letter_count_dict[letter] + wildcard_count):
                    keep_word = False
                    break
                elif wildcard_count > 0 and temp_letter_count_dict[letter] > letter_count_dict[letter]:
                    wildcard_count -= 1
            else:
                if wildcard_count > 0:
                    wildcard_count -= 1
                else:   
                    keep_word = False
                break
        
        if keep_word:
            matched_words.append(word)
    test_words = matched_words

    matching_words = []
    for reverse_check_word in test_words:
        keep_word = True
        #print("Checking word:", reverse_check_word, "against anchor letters:", lower_case_letters)
        for anchor_letter in lower_case_letters:
            if anchor_letter != "*" and anchor_letter != "":
                if anchor_letter not in reverse_check_word:
                    keep_word = False
        if keep_word:
            matching_words.append(reverse_check_word)
    test_words = matching_words

    matching_words = []
    for lettered_word in test_words:
        keep_word = True
        for letter in lettered_word:
            if letter in lower_red_letters:
                keep_word = False
                break
        if keep_word:
            matching_words.append(lettered_word)
    test_words = matching_words
    print("Test words length:", len(test_words))
    return test_words
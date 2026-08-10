"""
The test script for the word game generator.

Author: Chris Cusack
Date: 2026-08-09
"""
import trainboard
import numpy as np

def test_word_matches(words_list):
    """
    Test procedure for word matches in the list of words
    """
    try:
        letters = np.array(['a','g','l','z','y','i'])
        anchor_letters = np.array(['a'])
        pattern_string = r"^\w?\w?\w[a]\Z"
        #pattern_string = "oo*A"
        #pattern = trainboard.build_pattern(pattern_string)
        matched_words = trainboard.make_it_so_number_one(letters, anchor_letters, pattern_string, words_list)

        assert 'gala' in matched_words, 'gala not in word list.'
        print('TEST PASSED: gala found in ' + str(matched_words) + ' for pattern ' + pattern_string)

        assert 'vwbeetle' not in matched_words, 'vwbeetle not in word list.'
        print('TEST PASSED: vwbeetle not found in ' + str(matched_words))

        letters = np.array(['a','m','l','z','o','i'])
        anchor_letters = np.array(['a','l'])
        matched_words = trainboard.make_it_so_number_one(letters, anchor_letters, r"^[a]\w[a]\w?\w?\Z", words_list)

        assert 'alamo' in matched_words, 'alamo not in word list.'
        print('TEST PASSED: alamo found in ' + str(matched_words))

        assert 'alamony' not in matched_words, 'alamony not in word list.'
        print('TEST PASSED: alamony not found in ' + str(matched_words))

        letters = np.array(['a','m','l','*','o','i'])
        anchor_letters = np.array(['a'])
        matched_words = trainboard.make_it_so_number_one(letters, anchor_letters, r"^[a]\w\w?\w?\w?\Z", words_list)

        assert 'alamo' in matched_words, 'alamo not in word list.'
        print('TEST PASSED: alamo found in ' + str(matched_words))

        assert 'alamony' not in matched_words, 'alamony not in word list.'
        print('TEST PASSED: alamony not found in ' + str(matched_words))

    except AssertionError as assert_error:
        print('TEST FAILED: ' + str(assert_error))
        return False

    return True

def test_letter_scores(words_list):
    '''
    Test procedure for letter scores in the list of words'''
    try:
        for word, expected_score in words_list:
            score = trainboard.word_score(word)
            assert score == expected_score, word + ' score returned ' + str(score) + ', expected ' + str(expected_score) +'.'
            print('TEST PASSED: ' + word + ' scored correctly.')


    except AssertionError as assert_error:
        print('TEST FAILED: ' + str(assert_error))
        return False

    return True

def test_grid_scores(words_list, grid_definition):
    '''
    Test procedure for grid scores in the list of words
    '''
    try:
        for i in range(len(words_list)):
            word, expected_score = words_list[i]
            mask = grid_definition[i]
            score = trainboard.multiplier_word_score(word, mask)
            assert score == expected_score, word + ' score returned ' + str(score) + ', expected ' + str(expected_score) +'.'
            print('TEST PASSED: ' + word + ' scored correctly.')
    except AssertionError as assert_error:
        print('TEST FAILED: ' + str(assert_error))
        return False
    return True

def test_expand_spaces(word, anchor_letters, expected_fit):
    '''
    Test procedure for expanding spaces in the list of words
    '''
    try:
        new_word, word_array = trainboard.expand_word(word, anchor_letters)
        assert word_array == expected_fit, 'expand word failed to find "' + word + '". '
        print("TEST PASSED: '" + word + "'")
    except AssertionError as assert_error:
        print('TEST FAILED: ' + str(assert_error) + 'Expected expanded word=' + str(expected_fit))
        print('      ==> word=' + word + ', new_word=' + new_word + ', word_array=' + str(word_array))
        return False
    return True


letters_scored_status = False
expand_spaces_status = False
words_list = trainboard.load_dictionary()
weighted_alphabet = trainboard.load_weighted_alphabet()
expand_spaces_status = test_expand_spaces('able', ['','','a','','',''],[' ',' ','a','b','l','e'])
expand_spaces_status = test_expand_spaces('as', ['','','a','','',''],[' ',' ','a','s',' ',' '])
expand_spaces_status = test_expand_spaces('has', ['','','a','','',''],[' ','h','a','s',' ',' '])

letters_scored_status = test_letter_scores([
    ['alpha',10],
    ['beta',7],
    ['yellow',15],
    ['spam',8],
    ['just',14]
    ])

if letters_scored_status and expand_spaces_status:
    print('All Tests Passed for Module Trainboard')
else:
    print('One or more tests failed for Module Trainboard:')
    print('letters_scored_status=' + str(letters_scored_status))
    print('expand_spaces_status=' + str(expand_spaces_status)) 

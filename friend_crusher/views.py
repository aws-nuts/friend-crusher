import json
from django.contrib.sites import requests
from django.http import JsonResponse
from django.shortcuts import render
import trainboard
from django.views.decorators.csrf import csrf_exempt, csrf_protect
import numpy as np

@csrf_exempt
def crossplay(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        # Process the data as needed
        return JsonResponse({'status': 'success', 'data': data})
    else:
        #return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=400)
        return render(request, 'crossplay2.html', {'message': 'Play below', 'numbers': [2, 3, 4, 5, 6, 7, 8, 9, 10]})


@csrf_exempt
def how_to(request):
    return render(request, 'how_to.html')

@csrf_protect
def word_options(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        print("Received data for word options:", data)
        max_letters = data['max_letters']
        numbers = [max_letters]
        print("Selected letters:", numbers[0])
        playable_letters = data['playable_letters']
        if playable_letters:
            playable_letters = playable_letters.lower()
        print("Playable letters:", playable_letters)
        tiles = data['tiles']
        anchor_letters_array = []
        mask = ""
        visual_mask = []
        pattern_string = '^'
        min_word_length = int(numbers[0])
        min_anchor_letter = 0
        max_anchor_letter = 0
        multiplier_list = []
        for i in range(0,int(numbers[0])):
            #print('letter'+str(i+1))
            #anchor_letter = data['letter' + str(i + 1)]
            anchor_letter = tiles[i]['letter']
            #multiplier = data['multiplier' + str(i + 1)]
            multiplier = tiles[i]['multiplier']
            print("Anchor letter[i]:", anchor_letter + "[" + str(i) + "]")
            anchor_letters_array.append(anchor_letter.lower())
            print("Multiplier:", multiplier)
            if multiplier == "1":
                multiplier_list.append("")
            else:
                multiplier_list.append(multiplier)
            if mask != "":
                mask += " "
            if multiplier == "1":
                mask += "_"
            else:
                mask += multiplier
            if anchor_letter == "":
                #mask += "_"
                pattern_string += '\w?'
                visual_mask.append("")
            else:
                #mask += anchor_letter.lower()
                
                pattern_string += '[' +anchor_letter.lower() + ']'
                visual_mask.append(anchor_letter.lower())
                if min_anchor_letter == 0:
                    min_anchor_letter = i+1
                max_anchor_letter = i+1
        pattern_string += '\Z'
        print("Mask:", mask)
        min_word_length = max_anchor_letter - min_anchor_letter + 1
        print("Min word length:", min_word_length)

        letters = np.array(list(playable_letters))
        print("Letters:", letters)
        anchor_letters = np.array(anchor_letters_array)
        print(" == > Anchor letters:", anchor_letters)

        words_list = trainboard.load_dictionary()
        weighted_alphabet = trainboard.load_weighted_alphabet()
        print("about to match words...")
        matched_words, word_arrays_list = trainboard.engage(letters,anchor_letters)
        #print("Matched words:", matched_words)
        #print("Matched words array list:", word_arrays_list)
        prioritized_matching_words = trainboard.prioritize_matching_words(matched_words, weighted_alphabet)
        word_scores = []
        letter_values = []
        
        for i in range(len(matched_words)):
            word = matched_words[i]
            word_array = word_arrays_list[i]
            letter_values = []
            score, letter_values = trainboard.multiplier_word_score(word_array, mask, visual_mask, playable_letters)
            #print(word, len(word), word_array, len(word_array), letter_values, len(letter_values))

            word_formatted_for_display = []
            if len(word) > min_word_length:
                for i in range(len(word_array)):
                    formatted_position = ""
                    letter = word_array[i]
                    if letter == visual_mask[i]:
                        formatted_position += "<span class=\"ui grey inverted label\">&nbsp;" + letter
                    else:
                        formatted_position += "<span class=\"ui white label\">&nbsp;&nbsp;" + letter
                    if letter == ' ' or letter == '':
                        formatted_position += "&nbsp;&nbsp;&nbsp;"
                    if letter != ' ':
                        formatted_position += "<sup>" + str(letter_values[i]) + "</sup>"
                        if multiplier_list[i] != "":
                            formatted_position += "<sub>(" + str(multiplier_list[i]) + ")</sub>"
                    formatted_position += "</span>"
                    word_formatted_for_display.append(formatted_position)
                word_scores.append([word, word_formatted_for_display, score])
        word_scores.sort(key=lambda x: x[2], reverse=True)

        #return render(request, 'crossplay.html', {'message': 'Play analysis complete.', 'status': 'success', 'matching_words': prioritized_matching_words, 'playable_letters': playable_letters, 'visual_mask': visual_mask, 'word_scores': word_scores, 'max_anchor_letter': max_anchor_letter, 'min_anchor_letter': min_anchor_letter, 'multiplier_list': multiplier_list, 'numbers': [2, 3, 4, 5, 6, 7, 8, 9, 10]})
        return JsonResponse({'status': 'success', 'matching_words': prioritized_matching_words, 'playable_letters': playable_letters, 'visual_mask': visual_mask, 'word_scores': word_scores, 'max_anchor_letter': max_anchor_letter, 'min_anchor_letter': min_anchor_letter, 'multiplier_list': multiplier_list})
    else:
        return render(request, 'crossplay.html', {'message': 'Hello Newman', 'numbers': [2, 3, 4, 5, 6, 7, 8, 9, 10]})

@csrf_exempt
def wordle(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        # Process the data as needed
        return JsonResponse({'status': 'success', 'data': data, 'car': 'buick' })
    else:
        return render(request, 'play_five.html', {})

@csrf_protect
def solve_wordle(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        # https://8nghrtz457.execute-api.us-west-2.amazonaws.com/api/solve'
        print("Received data for wordle:", data)
        five_letter_pattern = trainboard.create_five_letter_pattern_string(data['letters'], data['colors'])
        print("Five letter pattern:", five_letter_pattern)
        words_list = trainboard.find_five_letter_word_matches(five_letter_pattern, data['letters'], data['red_letters'])
        return JsonResponse({'status': 'success', 'data': data, 'car': 'buick', 'words_list': words_list })
    else:
        return render(request, 'play_five.html', {})
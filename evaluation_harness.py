#evaluation_harness.py

#Name: Jevaughn Johnson
#Course ID#: 620173043
#Final Group Project

import time
import csv
from agents.frequency_agent import FrequencyAgent
from agents.random_agent import RandomAgent
from agents.entropy_agent import EntropyAgent
from word_loader import load_words, load_answers

def test_agents(agent, words):

    """
     Four evaluation metrics were used, 
     
     Firstly success rate which is the percentage of games where the agent successfully found the word
     
     Secondly is the average guesses which is the average number of guesses it took each agent to find the word in a successful attempt across the games played
     
     Thirdly is the average execution time, which is the average time (in seconds) it took each agent to complete their games
     
     Lastly is the average elimination efficiency, which is the average percentage of elimination of words each agent did per guess
     when cutting down the list of potential candidates. This was calculated for each game and then averaged across all the games played.
     Guesses where only one candidate remains are excluded.
     
    """
    games_won = 0
    games_played = 0
    games_skipped = 0 #stores number of games skipped which can arise due to invalid guesses
    guesses = []
    execution_times = []
    elimination_rates =[]

    for word in words:#goes through the list of words, where word is the secret answer
        try:
            start = time.perf_counter()#timer for the start of the calculation for execution time
            result = agent.play(word)
            end = time.perf_counter()#timer for the end of the calculation for execution time

        except ValueError as e :
            print(f"Encountered an Error. Word {word} was skipped: {e}")
            games_skipped+=1
            continue

        exec_time = end-start
        execution_times.append(exec_time)
        games_played += 1

        if result["solved"]:
            games_won += 1
            guesses.append(result["guesses"]) #appends the number of guesses the agent took to reach the corrrect one, hence only appended for successful attempts
        candidate_counts = [len(agent.answers)] + result["candidate_counts"]#stores a list containing firstly the initial number of potential word candidates then the subsequent number of candidates ones after each guess
        elim_efficiency_per_game = []

        for i in range(len(candidate_counts) - 1):#goes through each of the candidate count list to calculate efficiency
            if candidate_counts[i] > 1: # overlooks guesses where only one candidate remains
                efficiency = Candidate_elimination_efficiency(candidate_counts[i], candidate_counts[i + 1])
                elim_efficiency_per_game.append(efficiency)

        if len(elim_efficiency_per_game) > 0:#checks to see if at least one elimination efficiency calculation was performed
            elimination_rates.append(calculate_average(elim_efficiency_per_game))

    return {"Success Rate(%)": round(success_rate(games_won, games_played+games_skipped),4),"Average Number of Guesses": round(calculate_average(guesses),4), #returns a dictionary of statistics 
            "Average Execution Time(s)": round(calculate_average(execution_times),8),
        "Average Elimination Efficiency(%)": round(calculate_average(elimination_rates),4)
    }

def success_rate(games_won,games_played):#success rate formmula
 try:
   rate = (games_won/games_played)*100
 except ZeroDivisionError:
    rate = 0
 return rate



def Candidate_elimination_efficiency(before_elim,after_elim): #calculates efficiency based on how many candidates were eliminated
    try:
        efficiency = ( (before_elim-after_elim)/ before_elim)*100
    except ZeroDivisionError:
        efficiency = 0

    return efficiency

def calculate_average(values):#template formula for calculating averages
    try:
        avg = sum(values) / len(values)
    except ZeroDivisionError:
        avg = 0

    return avg
def export_stat_results(results_list):
    csv_filename = "WordleResults.csv"

    field_names = ["Agent", "Word Length","Success Rate(%)", "Average Number of Guesses","Average Execution Time(s)","Average Elimination Efficiency(%)"]

    with open(csv_filename, mode='w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=field_names)
        writer.writeheader() 
        writer.writerows(results_list)  
    print(f"Evaluation results exported to {csv_filename}")





if __name__ == "__main__":
    results_list = []

    for length in range(5, 11):#loops from 5 - 10 word lengths 
        words = load_words(length)
        answers = load_answers(length)

        frequency_agent = FrequencyAgent(words, words, length) # Initialises an instance of the agent class where all valid guess words are the same as its initial pool of candidate words
        random_agent = RandomAgent(words, words, length,seed=67)
        entropy_agent = EntropyAgent(words,words,length)
        print(f"Beginning evaluation of agents for {length}-letter words.")#prints notification of the commencing of evaluation

        frequency_results = test_agents(frequency_agent, answers) #tests each agent by playing a game for every possible secret word
        random_results = test_agents(random_agent, answers)
        entropy_results = test_agents(entropy_agent, answers)
 
        frequency_results["Agent"] = "Frequency" #adds key-value pair for agent and the type
        random_results["Agent"] = "Random"
        entropy_results["Agent"] = "Entropy"

        frequency_results["Word Length"] = length #adds key-value pair for the length of word tested
        random_results["Word Length"] = length
        entropy_results["Word Length"] = length

        results_list.append(frequency_results)
        results_list.append(random_results)
        results_list.append(entropy_results)

        print("Frequency Agent: ", frequency_results)
        print("Random Agent: ", random_results)
        print("Entropy Agent: ",entropy_results)

    export_stat_results(results_list)


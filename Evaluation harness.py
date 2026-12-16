#Name: Jevaughn Johnson
#Course ID#: 620173043
#Final Group Project

#import different agents

import time
from Frequency_Wordle_agent import Frequency_Agent #other agents


def test_agents(agent, words):
    games_won = 0
    games_played = 0
    guesses = []
    execution_times = []
    elimination_rates =[]

    for word in words:
        start = time.perf_counter()#timer for the start of the calculation for execution time
        try:
            result = agent.play(word)
        except ValueError :
            continue
        end = time.perf_counter()#timer for the end of the calculation for execution time

        exec_time = end-start
        execution_times.append(exec_time)
        games_played += 1

        if result["solved"]:
            games_won += 1
            guesses.append(result["guesses"]) #appends the number of guesses the agent took to reach the corrrect one, hence only appended for successful attempts
        candidate_counts = [len(agent.answers)] + result["candidate_counts"]#stores a list of the candidate counts per game, with the initial count then after the subsequent ones after each guess
        elim_efficiency_per_game = []

        for i in range(len(candidate_counts) - 1):#goes through each the candidate count list to calculate efficiency
            if candidate_counts[i] > 1: # overlooks guesses where only one candidate remains
                efficiency = Candidate_elimination_efficiency(candidate_counts[i], candidate_counts[i + 1])
                elim_efficiency_per_game.append(efficiency)

        if len(elim_efficiency_per_game) > 0:#checks to see if at least one elimination has occurred
            elimination_rates.append(calculate_average(elim_efficiency_per_game))

    return {"success_rate": success_rate(games_won, games_played),"average_guesses": calculate_average(guesses), #returns a dictionary of statistics 
            "average_execution_time": calculate_average(execution_times),
        "average_elimination_efficiency": calculate_average(elimination_rates)
    }

def success_rate(games_won,games_played):#success rate formmula
 try:
   rate = (games_won/games_played)*100
 except ZeroDivisionError:
    rate = 0
 return rate



def Candidate_elimination_efficiency(before_elim,after_elim): #calculates efficieency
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

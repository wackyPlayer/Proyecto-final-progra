"""
Final python project

Authored by Juan Pablo Guardado Baez, Leon Roberto Cervantes and Maximo Homero Soria Rocha

""" 
import csv, matplotlib.pyplot as plt
from random import randint
def fill_matrix_from_csv(file_name,sample): # funcion que llena una matriz desde un csv con una cierta cantidad de datos
    with open(file_name)as data:
        reader = csv.reader(data)
        headers = next(reader)
        matrix = []
        for i in range(sample):
            matrix.append(next(reader))
    return headers, matrix
def number_strings(matrix): # funcion que convierte datos numericos de string a int o float
    new_matrix = []
    for row in matrix:
        new_row = []
        for value in row:
            try :
                new_value = int(value)
            except:
                try:
                    new_value = float(value)
                except:
                    new_value = value
            finally:
                new_row.append(new_value)
        new_matrix.append(new_row)
    return new_matrix
def reformat_time(matrix): # function to standardize strings that represent time in traffic accidents dataset
    for row in matrix:
        dirty = row[0]
        if dirty[-1] == "M":
            if dirty[-2] == "P":
                t = str(int(dirty[11:13]) + 12)
                clean = dirty[:11] + t + dirty[13:16]
            else:
                clean = dirty[:16]
        else:
            clean = dirty
        row[0] = clean
    return matrix
def instance_counter(matrix, column): #counts instances of each value or range and the total
    if column == 0:
        print("retard")#time range thingamajig
    else:
        values = []
        for row in matrix:
            values.append(row[column])
        labels = []
        counts = []
        for value in values:
            if value not in labels:
                labels.append(value)
                counts.append(values.count(value))
        return labels, counts
def percentage_graph(header,labels,counts):
    total = sum(counts)
    percentages = [100 * c / total for c in counts]

    plt.pie(counts, labels = labels)
    plt.show() 
    
#def menu():
    #crash_date	traffic_control_device	weather_condition	lighting_condition	first_crash_type	trafficway_type	roadway_surface_cond	intersection_related_i	prim_contributory_cause	num_units	most_severe_injury


def main():
    headers, matrix = fill_matrix_from_csv("traffic_accidents_trimmed.csv",10000)
    matrix = number_strings(matrix)
    matrix = reformat_time(matrix)
    column = randint(1,10) #change for menu()
    header = headers[column]
    labels, counts = instance_counter(matrix,column)
    percentage_graph(header,labels,counts)
main()

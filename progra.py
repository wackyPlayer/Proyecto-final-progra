"""
Final python project

Authored by Juan Pablo Guardado Baez, Leon Roberto Cervantes and Maximo Homero Soria Rocha

""" 
import csv, matplotlib.pyplot as plt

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
                clean = dirty[:11] + t + dirty[13:16]  # quick comment that 11 and 12 in string are the hour and 16 the last digit of minutes
            else:
                clean = dirty[:16]
        else:
            clean = dirty
        hour = int(clean[11:13])
        match hour:
            case 0|1|2|3|4|5:
                tod = "dawn"
            case 6|7|8|9|10|11:
                tod = "morning"
            case 12|13|14|15|16|17:
                tod = "afternoon"
            case 18|19|20|21|22|23|24:
                tod = "night"
        row[0] = tod
        month = int(clean[:2])
        match month:
            case 11|12|1:
                ssn = "winter"
            case 2|3|4:
                ssn = "spring"
            case 5|6|7:
                ssn = "summer"
            case 8|9|10:
                ssn = "autumm"
        row.insert(0,ssn)
    return matrix     
def instance_counter(matrix, column): #counts instances of each value or range and the total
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
def percentage_graph(header,labels,counts): # unused temporary pie graph 
    plt.pie(counts, labels = labels)
    plt.show() 
def menu():
    while True:
        try:
            print("""
Traffic and accidents data analyzer

0\taccidents by season
1\taccidentstime of day
2\ttraffic_control_device
3\tweather_condition
4\tlighting_condition
5\tfirst_crash_type
6\ttrafficway_type
7\troadway_surface_cond
8\tintersection_related_i
9\tprim_contributory_cause
10\tnum_units
11\tmost_severe_injury""")
            colu = int(input("What data column do you want to analyze? : "))
            return colu
        except:
            print("Invalid selection")
            break
def main():
    headers, matrix = fill_matrix_from_csv("traffic_accidents_trimmed.csv",10000)
    matrix = number_strings(matrix)
    matrix = reformat_time(matrix)
    print(matrix[2])
    column = menu()
    header = headers[column]
    labels, counts = instance_counter(matrix,column)
    percentage_graph(header,labels,counts)
main()


def printArray(array):
    for i in range(len(array)):
        print(array[i], end=", ")
    print("")


def bubbleSort(array):
    for i in range(len(array)):
        print("Petla: " + str(i))
        for j in range(len(array) - i - 1):
            if array[j] > array[j + 1]:
                array[j], array[j + 1] = array[j + 1], array[j]
                print("zamieniam: " + str(array[j]) + " z " + str(array[j + 1]) + "\n")
            else:
                print("bez zmian \n")
            printArray(array)

    return array

tab= [11,64,32,57,91,5,48,23,88,71]

printArray(tab)
bubbleSort(tab)


shell():
    h = 1
    while h < (n/9):
        h = 3h + 1

    while h > 0
        for (i = h+1; i < n ; ++i)
            x = A[i]
            j = i
            while j >= h and x < A[j-h]
                A[j] = A[j-h]
                j = j-h
            A[j] = x
        h = h div 3

losowanie():
    a = random(1,n)
    b = random(1,n)

    if(a+b=n):
        c = 2*a * b
    else if (a + b < n):
        c = a * b
    else:
        c = 0



sort(d,g):
    if(d < g):
        t = A[d]
        s = g
        for(i = g downto d + 1):
            if (A[i] > t):
                swap(A[s],A[i])
                s = s-1
        swap(A[d],A[s])
        sort(d,s-1)
        sort(s+1,g)
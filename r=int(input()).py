r=int(input())
u=int(input())
arr=list(map(int,input().split()))
total=0
for i in range(len(arr)):
    food=r*u
    total+=arr[i]
    if total>=food:
        print(i+1)
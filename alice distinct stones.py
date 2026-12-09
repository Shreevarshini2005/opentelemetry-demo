n = int(input())

nums = list(map(int, input().split()))

count = 0
seen = []

for i in range(len(nums)):

    if nums[i] not in seen:
        seen.append(nums[i])

    elif nums[i] in seen:
        nums = nums[3:]
        count += 1
        break

print(count)
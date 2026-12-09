nums = list(map(int, input().split()))



left = 0
count = 0

for i in range(len(nums) - 1):

    left += nums[i]
    total = sum(nums)


    right = total - left

    diff = abs(right - left)

    if diff % 2 == 0:
        count += 1

print(count)


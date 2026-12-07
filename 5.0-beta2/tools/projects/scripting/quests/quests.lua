local quests = {
  { name = "Find the key", reward = 50 },
  { name = "Open the gate", reward = 120 },
}

local total = 0
for _, q in ipairs(quests) do
  total = total + q.reward
end
print("Total reward: " .. total)

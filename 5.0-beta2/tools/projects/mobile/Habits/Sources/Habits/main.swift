struct Habit {
    let name: String
    var streak: Int

    mutating func checkIn() {
        streak += 1
    }
}

var run = Habit(name: "Run", streak: 4)
run.checkIn()
print("\(run.name): \(run.streak) days")

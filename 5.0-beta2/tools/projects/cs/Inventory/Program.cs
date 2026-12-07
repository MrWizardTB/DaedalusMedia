record Item(string Name, int Count);

var stock = new List<Item> { new("Sword", 2), new("Shield", 0) };

foreach (var item in stock.Where(i => i.Count > 0))
{
    Console.WriteLine($"{item.Name}: {item.Count}");
}

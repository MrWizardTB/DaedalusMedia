import java.util.List;

public class App {
    record Book(String title, int year) {}

    public static void main(String[] args) {
        var books = List.of(new Book("Dune", 1965),
                         new Book("Emma", 1815));
        books.stream()
             .filter(b -> b.year() > 1900)
             .forEach(b -> System.out.println(b.title()));
    }
}

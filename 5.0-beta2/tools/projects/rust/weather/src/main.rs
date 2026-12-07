#[derive(Debug)]
struct Reading { city: &'static str, temp: f32 }

fn main() {
    let readings = [
        Reading { city: "Oslo", temp: 4.5 },
        Reading { city: "Lima", temp: 19.0 },
    ];
    let warmest = readings.iter().max_by(|a, b| a.temp.total_cmp(&b.temp));
    println!("{warmest:?}");
}

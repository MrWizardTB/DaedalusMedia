const projects = ["Atlas", "Lumen", "Orbit"];

function render(list: string[]): string {
  return list.map((p) => `<li>${p}</li>`).join("");
}

document.querySelector("#work")!.innerHTML = render(projects);
console.log(`${projects.length} projects`);

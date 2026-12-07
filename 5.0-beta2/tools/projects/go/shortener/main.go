package main

import "fmt"

func main() {
	links := map[string]string{
		"gh": "https://github.com",
		"go": "https://go.dev",
	}
	for key := range links {
		fmt.Println("/" + key)
	}
}

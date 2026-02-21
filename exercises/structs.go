package main

import "fmt"

type Point struct {
	X, Y float64
}

func (p Point) String() string {
	return fmt.Sprintf("(%g, %g)", p.X, p.Y)
}

func main() {
	p := Point{3.0, 4.0}
	fmt.Println(p)
}

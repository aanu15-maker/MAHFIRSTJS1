const prompt = require("prompt-sync")();

const n = Number(prompt("Enter a number to be tripled: "));
const word = prompt("Enter a word to be shouted: ");

const triple = n => n * 3;
const add = (b, a) => a + b;
const shout = text => {
  const loud = text.toUpperCase();
  return loud + "!";
};

console.log(triple(n));
console.log(add(n, 4));
console.log(shout(word));


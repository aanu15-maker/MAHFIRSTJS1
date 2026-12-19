const prompt = require("prompt-sync")();

const n = Number(prompt("Enter a number to be tripled: "));
const word = prompt("Enter a word to be shouted: ");

const triple = n => n * 3;
const shout = text => {
  const loud = text.toUpperCase();
  return loud + "!";
};

console.log(triple(n));
console.log(shout(word));


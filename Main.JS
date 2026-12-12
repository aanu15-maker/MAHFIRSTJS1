// Comparisons ( >  <  >=  <= ) give true or false.
// Combine them with:
//   &&  and (both sides are true)
//   ||  or  (at least one side is true)
//   !   not (flips true and false)
// Write a range with &&: age >= 12 && age <= 65.
//
// A ride at the fair: you may ride if you are at
// least 12 and at most 65. You get a discount if you
// are under 18 or at least 60. Read an age and print
// four lines:
//   1. is the age at least 12?   (already done)
//   2. may this person ride?
//   3. does this person get a discount?
//   4. the opposite of line 1, using !
//
// For this input:
//
//     30
//
// the output is:
//
// true
// true
// false
// false

const lines = require("fs").readFileSync(0, "utf8").split("\n");
const age = Number(lines[0]);
const oldEnough = age >= 12;
const mayRide = age >= 12 && age <= 65;
const discount = age < 18 || age >= 60;
console.log(oldEnough);
console.log(mayRide);
console.log(discount);
console.log(!oldEnough);

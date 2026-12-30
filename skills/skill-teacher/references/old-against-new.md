# Testing the old recipe against the new one

Three helpers, medium effort, one round.

1. **Task:** a small job, at most about 15 minutes, that needs the changed part. Use another case than the one that taught the lesson if there is one. Work that cannot be done small (a long run, something costly or impossible to undo) is tested on paper: the helper writes exactly what they would do, step by step.
2. **Before any run**, write 3 to 5 yes/no questions for the judge in `judge/questions.md`: the card's goal, the fault, and one thing that went well before.
3. **Two fresh helpers at the same time**, same model, inputs and words. Copy the recipes to `A/recipe/` and `B/recipe/` by the toss of a coin; write which is which in `key.txt` and in nothing the helpers or the judge get. Tell each: "Follow the recipe in <folder>/recipe/RECIPE.md. Do not open an installed skill of the same name, or anything outside this folder except the inputs named here. Save the result in <folder>/result/." Do not tell them there are two.
4. **One fresh judge** gets the task, the questions, and the `judge/` folder, with the two results copied in as `judge/A/` and `judge/B/`; no recipes, no key, no word about what changed. Looks: use the agent `realism-critic`, or the project's own critic, if there is one. The judge answers each question for A and for B with proof, then: A, B or no difference, and why.
5. Note time and extra rounds for both. Then open `key.txt`.

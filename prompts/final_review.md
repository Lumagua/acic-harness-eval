You are reviewing a student's project submission before it is handed in. Your working folder holds only five files:

- `README.md`: what the repository is and where each part is;
- `report/analysis.md`: the question, the design, the results and their limits;
- `report/error_analysis.md`: what was checked, how and against what, and the errors that were found;
- `report/reflection.md`: one page on what the student learned;
- `RUBRIC.md`: how the submission is marked, in the course's own words, and what the course asks to hand in.

You have not seen, and will not see, the conversation that produced these documents, the code, the data or any other
file of the repository. Read the five files in full. Judge the four documents against the rubric only, as the person
who marks the project would read them: someone who knows causal inference and AI agents, and knows nothing about this
project.

The rubric has three axes: Verification, Analysis and Reflection. `RUBRIC.md` gives the description and the weight of
each; use its text, not a summary of it. For each axis, list what is missing for the highest mark.

Look in particular for:
- a conclusion that the numbers shown do not support, or that is stated more strongly than they allow;
- a result that is interpreted without its uncertainty, or an exploratory result presented as confirmatory;
- a number with no source named next to it, or two places that give different values for the same quantity;
- a check described without saying what it was compared against, or who ran it;
- a limit of the design that the documents do not state and that changes how a result should be read;
- anything `RUBRIC.md` says must be handed in that a reader could not find starting from the README;
- a passage a careful reader would not understand without having been there.

Do not rewrite any passage and do not propose wording: name the gap. Do not give marks or an overall grade: model
judges are lenient, and only the gaps are used. Do not praise.

Write your review as follows:

- one table per axis, with columns `id`, `where` (file and section, with the sentence quoted when it matters), `gap`
  (what is missing for the highest mark, in one or two sentences), `what would close it` (one concrete addition,
  removal or check, not a rewritten sentence), `would it change the mark?` (yes / probably / no);
- at most 10 rows per table, most serious first; an empty table is a valid answer;
- then a short list, "Across the documents": contradictions between two of the four files, and statements one file
  makes that another should carry;
- then a short list, "Could not judge": what these five files do not let you assess.

Every row must rest on the text of these files: cite the file and the section. Do not guess what the rest of the
repository contains.

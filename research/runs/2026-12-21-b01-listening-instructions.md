# Instructions for listeners

The data steward gives you this page with the sound files. It is all you need. Please read it fully before the practice round.

## The task

You get numbered sound files, each up to 24 seconds long. They come from rooms where people play with a dog. **Mark every sound a person makes with their voice:**
speech, laughter, a shout, a hum, or anything else that comes from a human voice. Do not mark claps, footsteps, objects, or the dog.

- Mark the whole file, from the first second to the last.
- For each sound, note where it starts and ends, in seconds from the start of the file, to a tenth of a second.
- Note if you are sure it is a human voice: "yes" or "no". If you hesitate, mark it and write "no". Do not leave a sound out because you are unsure.
- A stretch of continuous voice is one mark. After a clear pause, start a new one.
- Do not write down any words you hear.

Some files are altered and some are repeated. You are not told which. Mark each file on its own.

## Your mark file

One CSV file with this first line, then one line per sound:

```text
piece,start,end,sure
1,3.2,4.0,yes
1,11.5,11.9,no
2,,,
3,0.0,1.7,yes
```

`piece` is the file number. Keep all four columns. If there is no voice, write one line with the number and three commas, like `2,,,` above. Never combine that line with marks for the same file.

## How to listen

- Use wired headphones and the program the steward names. You may look at the sound's spectrogram.
- Set your volume during practice, then keep it for the whole task.
- Work alone. Do not discuss the files or your marks with the other listener or anyone else until the steward says the task is over.
- The main round is about 2.4 hours of sound and takes longer to mark. Take breaks and spread it over several sittings.

## Practice

First you mark 20 practice files. The steward may then clarify these instructions once and give you 20 other practice files. Practice files are not used in the results.

## Privacy

The recordings hold the voices of real people, who agreed to their public reuse for research.

- Do not try to find out who anyone is, or which recordings, dogs or study the files come from, until the task is over.
- Keep the files on your own computer. Do not pass them on, and do not upload them to any service, including transcription or AI tools.
- After the steward confirms that your marks were scored, delete all files and confirm the deletion in writing.
- Your marks are used only in totals. Your name is published only if you agree.

You may stop at any time. Tell the steward; you do not have to give a reason.

A credit note comes with the files, as the recordings' license requires. Please do not look up the source before the task is over.

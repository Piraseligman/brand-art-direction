# Brand art direction

**From positioning to the right pictures.** A skill for Claude Code. You know what your brand stands for. This helps you decide how that should look.

![Four concept posters for the bike company Swapfiets](examples/series.jpg)

| Swapfiets promises | What people really do | So the pictures show |
|---|---|---|
| A bike that always works | They keep their broken bike and say: "I'll fix it this weekend" | That broken bike, still waiting. First it holds the coats, then the Christmas lights, then a bird's nest |

## Your positioning is clear. Now make it visible

You did the hard work. You know who you're for, what you promise and why you're different. Then you open a design tool, and your post looks like everybody else's.

There is a step in between. **A positioning says what people should believe. Art direction decides how they see and feel it.** This skill takes you from one to the other: one strong idea, a look, a voice and clear rules that belong to your brand.

**Why it works differently**

- **It starts with what you stand for.** Every color, object and word leads back to your positioning. Ask "why is this here?" and you get an answer.
- **It gives you ideas before pictures.** Five or six, each in one plain sentence. You choose the one you'd still remember tomorrow.
- **It thinks like an art director.** It borrows ways of thinking from more than seventy art directors, designers and image makers, from film and fashion to posters and brands.
- **It stays close to your brand.** It looks at your real website first, and puts every picture next to it before you see it.
- **It uses what the idea needs.** A real photo when there is one, 3D when no photo can say it.

**What you can do with it tomorrow**

You get a direction your whole team can work from. The writer knows how the brand talks. The designer knows what is fixed and what is free. The photographer knows what to shoot. And you know what to post next, because the content list is already there.

**Made for** growth teams, founders and people who do growth alone: everyone who has a good story and wants people to see it.

## What you put in, and what you get

**You give it:** your positioning, or one clear message. And true things about your customers.

**You get, on one page:**
1. One idea, in a sentence you could say to a friend
2. The rules that follow from it, each with a reason
3. How it looks and how it talks, with example pictures
4. The components: the parts you can use again
5. A content list: what to make now, soon and later

**[See a whole page, made for the pet tracker Tractive](examples/direction-page.jpg)**

## Real photos, 3D, or both

The skill looks for a real photo first. When no photo can say what you want, it builds the picture in 3D.

### With real photos

![Three concept posters for the pet tracker Tractive](examples/photos.jpg)

| Tractive promises | What people really do | So the pictures show |
|---|---|---|
| You always know where your pet is | They panic for an hour, and then find it having a very nice day | The pet, telling its side: "I knew where I was" |

### In 3D

![Three concept posters in 3D, two for Moneybird and one for Babbel](examples/others.jpg)

| | What they offer | What people really do | So the picture shows |
|---|---|---|---|
| **Moneybird** | You take a photo of a receipt, and it's saved | They put it "somewhere safe" and wash it with their socks | Receipts on the washing line |
| **Moneybird** | Bookkeeping that does more by itself | They are their own boss, and still work late | The last lit window in the building |
| **Babbel** | Short lessons to learn a language | They don't understand their in-laws, and just keep nodding | The whole family, who came to stay |

The Swapfiets pictures are made in 3D too.

## How it works

1. **It looks at your brand first.** Your website, your products, your latest posts. It keeps your colors, letters, kind of photos and tone.
2. **It reads your positioning** and says it back in plain words.
3. **It collects true things,** in your customers' own words.
4. **It gives you five or six ideas,** each in one plain sentence and of different kinds. You choose, and nothing is made before that.
5. **It sets the rules,** each with a reason.
6. **It makes an example picture** and puts it next to your own website. Cover the name: would a customer still know it's you?
7. **It takes out the components** and writes the content list.
8. **It puts everything on one page** and keeps a log, so next year starts with a new idea.

You decide at three moments: after the ideas, after the picture and at the end. What it learns about your brand goes into a folder of your own, `art-direction/<your brand>/`.

The look comes from your brand: Swapfiets already had the blue, the green button and the round letters, and Tractive the dashed line and the small map. Only the idea is new. The taste comes from you.

## Install

1. On this page, click **Code**, then **Download ZIP**, and open the ZIP.
2. Open the Terminal. Type `cd` and a space, drag the unpacked folder into the window and press Enter. Then paste this and press Enter:

```bash
mkdir -p ~/.claude/skills && cp -R skills/brand-art-direction ~/.claude/skills/
```

3. Start a new session in Claude Code and type:

```
/brand-art-direction Here is our positioning: ...
```

Does the name show up when you type `/brand`? Then it worked. Tested in Claude Code on a Mac.

You can also just ask: "How should our positioning look?"

The ideas, rules and content list work right away. For 3D pictures you also need [Blender](https://www.blender.org), Python and some free surfaces from [Poly Haven](https://polyhaven.com). [This page](skills/brand-art-direction/references/renders.md) explains how.

## Train your eye

Open `skills/brand-art-direction/library/index.html` in your browser. It shows strong pictures, and often a weaker version next to them, with one thing changed: the light, the crop, the size. Most of the strong ones are old paintings, prints and photos.

## About the examples

These are concepts, made to practice. Swapfiets, Tractive, Moneybird and Babbel didn't ask for them or approve them, and their names and brands belong to them. Is one of them yours and do you want it gone? Open an issue, and we'll take it down.

Pet photos: [holly jeans](https://unsplash.com/photos/beige-dog-sitting-on-ground-DjAZdxfPCj0), [paulinedrom](https://unsplash.com/photos/a-white-cat-sits-on-a-red-rooftop-EYuIOOnibJg) and [Jamie Street](https://unsplash.com/photos/brown-short-coated-dog-on-green-grass-field-near-body-of-water-during-daytime-y7boAQ5P1Bk), Unsplash. The trackers are drawn on, and the names and distances are made up.

## Credits and license

Made by [Pira Seligman](https://www.linkedin.com/in/piraseligman-growth/).

See [CREDITS.md](CREDITS.md) for the art directors and other makers we learned from, and where the pictures come from. Our own text, code and renders: [MIT](LICENSE). The pet photos stay under the Unsplash License. The old artworks in the library are in the public domain or free to use, each with its own source.

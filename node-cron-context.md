# Repository Context: node-cron

## Meta

- **Repository**: [https://github.com/kelektiv/node-cron](https://github.com/kelektiv/node-cron)
- **Framework**: Json
- **Generated**: 2026-03-20T07:47:42Z
- **Token budget**: 64,000
- **Files scanned**: 61
- **Files analyzed**: 58

## Architecture Overview

**node-cron** is a Json project written primarily in json, md, ts, yml. The repository contains 58 analyzed files organized across 6 top-level modules. Core source files: 40. Test coverage: 4 test files. Documentation: 1 files. The dependency graph contains 2 internal import edges, with 10 external dependencies. Most-imported modules: src, .github, examples. Entry points detected: package.json, tsconfig.json, codeql.yml, lint_pr_title.yml, release.yml.

## File Tree

```
repo/
├── .github/  (10 files)
│   ├── ISSUE_TEMPLATE/  (2 files)
│   │   ├── bug.yaml
│   │   └── feature.yaml
│   ├── workflows/  (5 files)
│   │   ├── codeql.yml
│   │   ├── lint_pr_title.yml
│   │   ├── release.yml
│   │   ├── scorecards.yml
│   │   └── test.yml
│   ├── PULL_REQUEST_TEMPLATE.md
│   ├── renovate.json
│   └── SECURITY.md
├── .husky/  (2 files)
│   ├── commit-msg
│   └── pre-commit
├── .vscode/  (1 files)
│   └── launch.json
├── examples/  (17 files)
│   ├── at_10_minutes.mjs
│   ├── at_midnight.mjs
│   ├── basic.mjs
│   ├── complex_expr.mjs
│   ├── every_10_minutes.mjs
│   ├── every_30_minutes_between_9_and_5.mjs
│   ├── get_next_runs.mjs
│   ├── in_the_past.mjs
│   ├── is_crontime_valid.mjs
│   ├── is_job_running.mjs
│   ├── long_running_on_tick.mjs
│   ├── mon_to_fri_at_11_30.mjs
│   ├── multiple_jobs.mjs
│   ├── object_param.mjs
│   ├── run_at_specific_date.mjs
│   ├── time_dom_syntax_with_tz.mjs
│   └── utc_offset_syntax.mjs
├── src/  (8 files)
│   ├── types/  (2 files)
│   │   ├── cron.types.ts
│   │   └── utils.ts
│   ├── constants.ts
│   ├── errors.ts
│   ├── index.ts
│   ├── job.ts
│   ├── time.ts
│   └── utils.ts
├── tests/  (4 files)
│   ├── cron.fuzz.ts
│   ├── cron.test.ts
│   ├── crontime.test.ts
│   └── threshold.test.ts
├── .commitlintrc
├── .editorconfig
├── .gitignore
├── .nvmrc
├── .prettierignore
├── .prettierrc
├── .releaserc
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── eslint.config.mjs
├── jest.config.json
├── LICENSE
├── logo.svg
├── package-lock.json
├── package.json
├── README.md
├── tsconfig.build.json
└── tsconfig.json
```

## Module Dependency Map


### src/ (8 files)
├── constants.ts ← imported by: cron.types.ts
└── job.ts ← imported by: cron.types.ts

External dependencies: *, @eslint, @typescript-eslint, child_process, eslint-plugin-jest, eslint-plugin-prettier, globals, luxon, typescript-eslint, {

## Entry Points & Configuration

### .prettierrc

```
{
	"arrowParens": "avoid",
	"endOfLine": "auto",
	"singleQuote": true,
	"trailingComma": "none",
	"useTabs": true
}

```

### CODE_OF_CONDUCT.md

```
# Contributor Covenant Code of Conduct

## Our Pledge

We as members, contributors, and leaders pledge to make participation in our
community a harassment-free experience for everyone, regardless of age, body
size, visible or invisible disability, ethnicity, sex characteristics, gender
identity and expression, level of experience, education, socio-economic status,
nationality, personal appearance, race, religion, or sexual identity
and orientation.

We pledge to act and interact in ways that contribute to an open, welcoming,
diverse, inclusive, and healthy community.

## Our Standards

Examples of behavior that contributes to a positive environment for our
community include:

- Demonstrating empathy and kindness toward other people
- Being respectful of differing opinions, viewpoints, and experiences
- Giving and gracefully accepting constructive feedback
- Accepting responsibility and apologizing to those affected by our mistakes,
  and learning from the experience
- Focusing on what is best not just for us as individuals, but for the
  overall community

Examples of unacceptable behavior include:

- The use of sexualized language or imagery, and sexual attention or
  advances of any kind
- Trolling, insulting or derogatory comments, and personal or political attacks
- Public or private harassment
- Publishing others' private information, such as a physical or email
  address, without their explicit permission
- Other conduct which could reasonably be considered inappropriate in a
  professional setting

## Enforcement Responsibilities

Community leaders are responsible for clarifying and enforcing our standards of
acceptable behavior and will take appropriate and fair corrective action in
response to any behavior that they deem inappropriate, threatening, offensive,
or harmful.

Community leaders have the right and responsibility to remove, edit, or reject
comments, commits, code, wiki edits, issues, and other contributions that are
not aligned to this Code of Conduct, and will communicate reasons for moderation
decisions when appropriate.

## Scope

This Code of Conduct applies within all community spaces, and also applies when
an individual is officially representing the community in public spaces.
Examples of representing our community include using an official e-mail address,
posting via an official social media account, or acting as an appointed
representative at an online or offline event.

## Enforcement

Instances of abusive, harassing, or otherwise unacceptable behavior may be
reported to the community leaders responsible for enforcement at
https://discord.gg/yyKns29zch.
All complaints will be reviewed and investigated promptly and fairly.

All community leaders are obligated to respect the privacy and security of the
reporter of any incident.

## Enforcement Guidelines

Community leaders will follow these Community Impact Guidelines in determining
the consequences for any action they deem in violation of this Code of Conduct:

### 1. Correction

**Community Impact**: Use of inappropriate language or other behavior deemed
unprofessional or unwelcome in the community.

**Consequence**: A private, written warning from community leaders, providing
clarity around the nature of the violation and an explanation of why the
behavior was inappropriate. A public apology may be requested.

### 2. Warning

**Community Impact**: A violation through a single incident or series
of actions.

**Consequence**: A warning with consequences for continued behavior. No
interaction with the people involved, including unsolicited interaction with
those enforcing the Code of Conduct, for a specified period of time. This
includes avoiding interactions in community spaces as well as external channels
like social media. Violating these terms may lead to a temporary or
permanent ban.

### 3. Temporary Ban

**Community Impact**: A serious violation of community standards, including
sustained inappropriate behavior.

**Consequence**: A temporary ban from any sort of interaction or public
communication with the community for a specified period of time. No public or
private interaction with the people involved, including unsolicited interaction
with those enforcing the Code of Conduct, is allowed during this period.
Violating these terms may lead to a permanent ban.

### 4. Permanent Ban

**Community Impact**: Demonstrating a pattern of violation of community
standards, including sustained inappropriate behavior, harassment of an
individual, or aggression toward or disparagement of classes of individuals.

**Consequence**: A permanent ban from any sort of public interaction within
the community.

## Attribution

This Code of Conduct is adapted from the [Contributor Covenant][homepage],
version 2.0, available at
https://www.contributor-covenant.org/version/2/0/code_of_conduct.html.

Community Impact Guidelines were inspired by [Mozilla's code of conduct
enforcement ladder](https://github.com/mozilla/diversity).

[homepage]: https://www.contributor-covenant.org

For answers to common questions about this code of conduct, see the FAQ at
https://www.contributor-covenant.org/faq. Translations are available at
https://www.contributor-covenant.org/translations.

```

### CONTRIBUTING.md

```
# Contributing to cron <!-- omit in toc -->

First off, thanks for taking the time to contribute! ❤️

All types of contributions are encouraged and valued. See the [Table of Contents](#table-of-contents) for different ways to help and details about how this project handles them. Please make sure to read the relevant section before making your contribution. It will make it a lot easier for us maintainers and smooth out the experience for all involved. The community looks forward to your contributions. 🎉

> And if you like the project, but just don't have time to contribute, that's fine. There are other easy ways to support the project and show your appreciation, which we would also be very happy about:

> - Star the project
> - Refer this project in your project's readme
> - Mention the project at local meetups and tell your friends/colleagues
> - Share the project on forums or social medias
> - Join the [Discord community](https://discord.gg/yyKns29zch)

## Table of Contents <!-- omit in toc -->

- [Code of conduct](#code-of-conduct)
- [I Have a Question](#i-have-a-question)
- [I Want To Contribute](#i-want-to-contribute)
  - [Reporting Bugs](#reporting-bugs)
  - [Suggesting Enhancements](#suggesting-enhancements)
  - [Submitting a Pull Request](#submitting-a-pull-request)
  - [Working With The Code](#working-with-the-code)
- [Coding Rules](#coding-rules)
  - [Source Code](#source-code)
  - [Commit Messages](#commit-messages)
- [Join The Project Team](#join-the-project-team)

## Code of Conduct

Help us keep `cron` open and inclusive. Please read and follow our [Code of conduct](CODE_OF_CONDUCT.md).

## I Have a Question

> If you want to ask a question, we assume that you have read the available [Documentation](https://github.com/kelektiv/node-cron#readme).

Before you ask a question, it is best to search for existing [Issues](https://github.com/search?q=repo%3Akelektiv%2Fnode-cron+&type=issues) that might help you. In case you have found a suitable issue and still need clarification, you can write your question in this issue. It is also advisable to search the internet for answers first.

If you then still feel the need to ask a question and need clarification, we recommend you join the [Discord community](https://discord.gg/yyKns29zch)! We will take care to answer you as soon as possible.

## I Want To Contribute

> ### Legal Notice <!-- omit in toc -->
>
> When contributing to this project, you must agree that you have authored 100% of the content, that you have the necessary rights to the content and that the content you contribute may be provided under the project license.

### Reporting Bugs

#### Before Submitting a Bug Report <!-- omit in toc -->

A good bug report shouldn't leave others needing to chase you up for more information. Therefore, we ask you to investigate carefully, collect information and describe the issue in detail in your report. Please complete the following steps in advance to help us fix any potential bug as fast as possible.

- Make sure that you are using the latest version.
- Determine if your bug is really a bug and not an error on your side e.g. using incompatible environment components/versions (Make sure that you have read the [documentation](https://github.com/kelektiv/node-cron#readme). If you are looking for support, you might want to check [this section](#i-have-a-question)).
- Perform a [search](https://github.com/search?q=repo%3Akelektiv%2Fnode-cron++label%3Atype%3Abug&type=issues) to see if the bug/error has already been reported. If it has, add a comment to the existing issue instead of opening a new one.
- Also make sure to search the internet (including Stack Overflow) to see if users outside of the GitHub community have discussed the issue.
- Collect information about the bug:
  - Stack trace (Traceback)
  - OS and Version
  - Version of the interpreter, compiler, SDK, runtime environment, package manager, depending on what seems relevant.
  - Possibly your input and the output
  - Can you reliably reproduce the issue? Can you also reproduce it with older versions?

#### How Do I Submit a Good Bug Report? <!-- omit in toc -->

We use GitHub issues to track bugs and errors. If you run into an issue with the project:

- Open a [Bug report issue](https://github.com/kelektiv/node-cron/issues/new/choose). (Since we can't be sure at this point whether it is a bug or not, we ask you not to talk about a bug yet and not to label the issue.)
- Explain the behavior you would expect and the actual behavior.
- Please provide as much context as possible and describe the _reproduction steps_ that someone else can follow to recreate the issue on their own. This usually includes your code. For good bug reports you should isolate the problem and create a reduced test case.
- Provide the information you collected in the previous section.

Once it's filed:

- The project team will label the issue accordingly.
- A team member will try to reproduce the issue with your provided steps. If there are no reproduction steps or no obvious way to reproduce the issue, the team will ask you for those steps and mark the issue as `cannot reproduce`. Bugs with the `cannot reproduce` tag will not be addressed until they are reproduced.
- If the team is able to reproduce the issue, it will be marked `bug`, as well as possibly other tags, and the issue will be left to be [implemented by someone](#your-first-code-contribution).

### Suggesting Enhancements

This section guides you through submitting an enhancement suggestion for cron, **including completely new features and minor improvements to existing functionality**. Following these guidelines will help maintainers and the community to understand your suggestion and find related suggestions.

#### Before Submitting an Enhancement <!-- omit in toc -->

- Make sure that you are using the latest version.
- Read the [documentation](https://github.com/kelektiv/node-cron#readme) carefully and find out if the functionality is already covered, maybe by an individual configuration.
- Perform a [search](https://github.com/search?q=repo%3Akelektiv%2Fnode-cron++label%3Atype%3Afeature&type=issues) to see if the enhancement has already been suggested. If it has, add a comment to the existing issue instead of opening a new one.
- Find out whether your idea fits with the scope and aims of the project. It's up to you to make a strong case to convince the project's developers of the merits of this feature. Keep in mind that we want features that will be useful to the majority of our users and not just a small subset. If you're just targeting a minority of users, consider writing an add-on/plugin library.

#### How Do I Submit a Good Enhancement Suggestion? <!-- omit in toc -->

Enhancement suggestions are tracked as [GitHub issues](https://github.com/kelektiv/node-cron/issues).

- Open a [Feature request issue](https://github.com/kelektiv/node-cron/issues/new/choose).
- Use a **clear and descriptive title** for the issue to identify the suggestion.
- Provide a **step-by-step description of the suggested enhancement** in as many details as possible.
- **Describe the current behavior** and **explain which behavior you expected to see instead** and why. At this point you can also tell which alternatives do not work for you.
- **Explain why this enhancement would be useful** to most cron users. You may also want to point out the other projects that solved it better and which could serve as inspiration.

### Submitting a Pull Request

Good pull requests, whether patches, improvements, or new features, are a fantastic help.
They should remain focused in scope and avoid containing unrelated commits.

**Please ask first** before embarking on any significant pull requests (e.g. implementing features, refactoring code), otherwise you risk spending a lot of time working on something that the project's maintainers might not want to merge into the project.

For ambitious tasks, open a [**draft** Pull Request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/changing-the-stage-of-a-pull-request#converting-a-pull-request-to-a-draft) as soon as possible, in order to get feedback and help from the maintainers and the community.

If you have never created a pull request before, welcome 🎉 😄.
[Here is a great tutorial](https://opensource.guide/how-to-contribute/#opening-a-pull-request) on how to send one :)

Here is a summary of the steps to follow:

1. [Set up the workspace](#set-up-the-workspace)
2. If you cloned a while ago, get the latest changes from upstream and update dependencies:

```bash
$ git checkout main
$ git pull upstream main
$ rm -rf node_modules
$ nvm use
$ npm install
```

3. Create a new topic branch (off the main project development branch) to contain your feature, change, or fix:

```bash
$ git checkout -b <topic-branch-name>
```

4. Make your code changes, following the [Coding Rules](#coding-rules)
5. Push your topic branch up to your fork:

```bash
$ git push origin <topic-branch-name>
```

6. [Open a Pull Request](https://help.github.com/articles/creating-a-pull-request/#creating-the-pull-request) with a clear title and description.

#### Do not force push to your pull request branch

Please do not force push to your PR's branch after you have created your PR, as doing so forces us to review the whole PR again.
This makes it harder for us to review your work because we don't know what has changed.
PRs will always be squashed by us when we merge your work.
Commit as many times as you need in your pull request branch, but please batch apply review suggestions.

If you're updating your PR branch from within the GitHub PR interface, use the default "Update branch" button.
This is the "Update with merge commit" option in the dropdown.

Force pushing a PR, or using the "Update with rebase" button is OK when you:

- make large changes on a PR which require a full review anyway
- bring the branch up-to-date with the target branch and incorporating the changes is more work than to create a new PR

#### Apply maintainer provided review suggestions

Maintainers can suggest changes while reviewing your pull request.
To apply these suggestions, please:

1. Batch the suggestions into a logical group by selecting the **Add suggestion to batch** button
1. Select the **Commit suggestions** button

Read the [GitHub docs, Applying suggested changes](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/incorporating-feedback-in-your-pull-request#applying-suggested-changes) to learn more.

#### Resolve review comments instead of commenting

A maintainer can ask you to make changes, without giving you a _suggestion_ that you can apply.
In this case you should make the necessary changes.

Once you've done the work, resolve the conversation by selecting the **Resolve conversation** button in the PR overview.
Avoid posting comments like "I've done the work", or "Done".

Read the [GitHub Docs, resolving conversations](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/commenting-on-a-pull-request#resolving-conversations) to learn more.

#### Re-requesting a review

Please do not ping your reviewer(s) by mentioning them in a new comment.
Instead, use the re-request review functionality.
Read more about this in the [GitHub docs, Re-requesting a review](https://docs.github.com/en/free-pro-team@latest/github/collaborating-with-issues-and-pull-requests/incorporating-feedback-in-your-pull-request#re-requesting-a-review).

#### Discord collaboration with maintainers

The codebase can be difficult to navigate, especially for a first-time contributor.
We don't want you spending an hour trying to work out something that would take us only a minute to explain.

For that reason, you'll find a `#development` channel on our [Discord community](https://discord.gg/yyKns29zch),
dedicated to helping anyone who's working on or considering Pull Requests for `cron`.

### Working With The Code

#### Set up the workspace

[Fork](https://docs.github.com/en/get-started/quickstart/contributing-to-projects#forking-a-repository) the project, [clone](https://docs.github.com/en/get-started/quickstart/contributing-to-projects#cloning-a-fork) your fork, configure the remotes and install the dependencies:

```bash
# Clone your fork of the repo into the current directory
$ git clone git@github.com:<your-username>/node-cron.git # or https://github.com/<your-username>/node-cron.git for HTTPS

# Navigate to the newly cloned directory
$ cd node-cron

# Assign the original repo to a remote called "upstream"
$ git remote add upstream git@github.com:kelektiv/node-cron.git # or https://github.com/kelektiv/node-cron.git for HTTPS

# Switch your node version to the version defined by the project as the development version
# This step assumes you have already installed and configured https://github.com/nvm-sh/nvm
# You may need to run `nvm install` if you have not already installed the development node version
$ nvm use

# Install the dependencies
$ npm install
```

#### Lint

This repository uses [ESLint](https://eslint.org) and [Prettier](https://prettier.io) for linting and formatting.

Before pushing your code changes make sure there are no linting errors with `npm run lint`.

**Tips**:

- Most linting errors can be automatically fixed with `npm run lint:fix`.
- Install the [ESLint plugin](https://eslint.org/docs/latest/use/integrations) for your editor to see linting errors directly in your editor and automatically fix them on save.

#### Tests

This repository uses [Jest](https://jestjs.io) for writing and running tests.

Before pushing your code changes make sure all **tests pass** and the **coverage thresholds are met**:

```bash
$ npm run test
```

**Tips:**

- run a single test file with `npm run test -- <file path>`, for example `npm run test -- tests/crontime.test.ts`
- run a subset of test files with `npm run test -- <glob>`, for example `npm run test -- tests/*.test.ts`
- run a single test case with `npm run test -- -t '<test case name regex>'`, for example `npm run test -- -t 'should parse .*'`
- run in watch mode with `npm run test:watch` to automatically run a test case when you modify it or the associated source code (above tips also work with this command)

## Coding Rules

### Source Code

To ensure consistency and quality throughout the source code, all code modifications must have:

- No [linting](#lint) errors
- A [test](#tests) for every possible case introduced by your code change
- [Valid commit message(s)](#commit-messages)
- Documentation for new features
- Updated documentation for modified features

### Commit Messages

#### Atomic commits

If possible, make [atomic commits](https://en.wikipedia.org/wiki/Atomic_commit), which means:

- a commit should contain exactly one self-contained functional change
- a functional change should be contained in exactly one commit
- a commit should not create an inconsistent state (such as test errors, linting errors, partial fix, feature without documentation, etc...)

A complex feature can be broken down into multiple commits as long as each one maintains a consistent state and consists of a self-contained change.

#### Commit message format

Each commit message consists of a **header**, a **body** and a **footer**.
The header has a special format that includes a **type**, a **scope** and a **subject**:

```commit
<type>(<scope>): <subject>
<BLANK LINE>
<body>
<BLANK LINE>
<footer>
```

The **header** is mandatory and the **scope** of the header is optional.

The **footer** can contain a [closing reference to an issue](https://help.github.com/articles/closing-issues-via-commit-messages).

#### Revert

If the commit reverts a previous commit, it should begin with `revert: `, followed by the header of the reverted commit.
In the body it should say: `This reverts commit <hash>.`, where the hash is the SHA of the commit being reverted.

#### Type

The type must be one of the following:

|    Type    | Title                    | Description                                                                                                 |
| :--------: | ------------------------ | ----------------------------------------------------------------------------------------------------------- |
|   `feat`   | Features                 | A new feature                                                                                               |
|   `fix`    | Bug Fixes                | A bug Fix                                                                                                   |
|   `docs`   | Documentation            | Documentation only changes                                                                                  |
|  `style`   | Styles                   | Changes that do not affect the meaning of the code (white-space, formatting, missing semi-colons, etc)      |
| `refactor` | Code Refactoring         | A code change that neither fixes a bug nor adds a feature                                                   |
|   `perf`   | Performance Improvements | A code change that improves performance                                                                     |
|   `test`   | Tests                    | Adding missing tests or correcting existing tests                                                           |
|  `build`   | Builds                   | Changes that affect the build system or external dependencies (example scopes: gulp, broccoli, npm)         |
|    `ci`    | Continuous Integrations  | Changes to our CI configuration files and scripts (example scopes: Travis, Circle, BrowserStack, SauceLabs) |
|  `chore`   | Chores                   | Other changes that don't modify src or test files                                                           |
|  `revert`  | Reverts                  | Reverts a previous commit                                                                                   |

#### Subject

The subject contains succinct description of the change:

- use the imperative, present tense: "change" not "changed" nor "changes"
- don't capitalize first letter
- no dot (.) at the end

#### Body

Just as in the **subject**, use the imperative, present tense: "change" not "changed" nor "changes".
The body should include the motivation for the change and contrast this with previous behavior.

#### Footer

The footer should contain any information about **Breaking Changes** and is also the place to reference GitHub issues that this commit **Closes**.

**Breaking Changes** should start with the word `BREAKING CHANGE:` with a space or two newlines.
The rest of the commit message is then used for this.

#### Examples

```commit
fix(pencil): stop graphite breaking when too much pressure applied
```

```commit
feat(pencil): add 'graphiteWidth' option

Fix #42
```

```commit
perf(pencil): remove graphiteWidth option

BREAKING CHANGE: The graphiteWidth option has been removed.

The default graphite width of 10mm is always used for performance reasons.
```

## Join The Project Team

This project is looking for help! If you're interested in helping with the project on a regular basis, please reach out to us on the [Discord community](https://discord.gg/yyKns29zch).

## Attribution <!-- omit in toc -->

This guide is based on the [**contributing-gen**](https://github.com/bttger/contributing-gen), [**semantic-release**'s `CONTRIBUTING.md`](https://github.com/semantic-release/semantic-release/blob/master/CONTRIBUTING.md) and [**renovate**'s `CONTRIBUTING.md`](https://github.com/renovatebot/renovate/blob/main/.github/contributing.md).

```

### LICENSE

```
The MIT License (MIT)
Copyright © 2017 Nicholas Campbell <nicholas.j.campbell@gmail.com>

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the “Software”), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

```

### tsconfig.json

```
{
	"compilerOptions": {
		"target": "ES2015",
		"module": "commonjs",
		"outDir": "./dist",
		"incremental": true,
		"declaration": true,
		"removeComments": true,
		"esModuleInterop": true,
		"allowSyntheticDefaultImports": true,
		"sourceMap": false,
		"noErrorTruncation": true,
		"resolveJsonModule": true,

		/**
		 * strictest Typescript possible
		 */
		"strict": true,
		"forceConsistentCasingInFileNames": true,
		"noFallthroughCasesInSwitch": true,
		"noImplicitReturns": true,
		"noPropertyAccessFromIndexSignature": true,
		"noImplicitOverride": true,
		"exactOptionalPropertyTypes": true,
		"noUncheckedIndexedAccess": true,
		"allowUnusedLabels": false,
		"allowUnreachableCode": false,
		"noUnusedLocals": true,
		"noUnusedParameters": true,
		"strictPropertyInitialization": true
	}
}

```

### .github/SECURITY.md

```
# Security Policy

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Instead, please report it in a private conversation with one or more of our maintainers [on Discord](https://discord.gg/yyKns29zch).

Please encrypt your message to us using our PGP key. The key fingerprint is:

```
A656 0650 74D2 6C7D CF6E D0F4 0784 3C69 92BF C9FA
```

The key is available from [keyserver.ubuntu.com](https://keyserver.ubuntu.com/pks/lookup?search=0xA656065074D26C7DCF6ED0F407843C6992BFC9FA&fingerprint=on&op=index).

Please include the requested information listed below (as much as you can provide) to help us better understand the nature and scope of the possible issue:

- Full paths of source file(s) related to the manifestation of the issue
- The location of the affected source code (tag/branch/commit or direct URL)
- Any special configuration required to reproduce the issue
- Step-by-step instructions to reproduce the issue
- Proof-of-concept or exploit code (if possible)
- Impact of the issue, including how an attacker might exploit the issue

Please get in touch and give the project contributors a chance to resolve the vulnerability and issue a new release prior to any public exposure; this helps protect the project's users and provides them with a chance to upgrade and/or update in order to protect their applications.

## Preferred Languages

We prefer all communications to be in English.

## Policy

`cron` follows the principle of [Coordinated Vulnerability Disclosure](https://cheatsheetseries.owasp.org/cheatsheets/Vulnerability_Disclosure_Cheat_Sheet.html#responsible-or-coordinated-disclosure).

```


*... 8 more files truncated to fit token budget.*

## Core Source

### src/constants.ts

```
// src/constants.ts

export const CONSTRAINTS = Object.freeze({
export const PARSE_DEFAULTS = Object.freeze({
export const ALIASES = Object.freeze({
export const TIME_UNITS_MAP = Object.freeze({
export const TIME_UNITS = Object.freeze(Object.values(TIME_UNITS_MAP)) as [
export const TIME_UNITS_LEN: number = TIME_UNITS.length;
export const PRESETS = Object.freeze({
export const RE_WILDCARDS = /\*/g;
export const RE_RANGE = /^(\d+)(?:-(\d+))?(?:\/(\d+))?$/g;
```

### src/job.ts

```
// src/job.ts

import { spawn } from 'child_process';
import { CronError, ExclusiveParametersError } from './errors';
import { CronTime } from './time';
import {
	CronCallback,
	CronCommand,
	CronContext,
	CronJobParams,
	CronOnCompleteCallback,
	CronOnCompleteCommand,
	WithOnComplete
} from './types/cron.types';
export class CronJob {
  cronTime: CronTime
  unrefTimeout = false
  lastExecution: Date | null = null
  runOnce = false
  context: CronContext<C>
  onComplete?: WithOnComplete<OC> extends true
		? CronOnCompleteCallback
		: undefined
  waitForCompletion = false
  errorHandler?: CronJobParams<OC, C>['errorHandler']
  name?: string
  threshold = 250
  private _isActive = false
  private _isCallbackRunning = false
  private _timeout?: NodeJS.Timeout
  private _callbacks: CronCallback<C, WithOnComplete<OC>>[] = []
  get isActive() {
		return this._isActive;
	}
  get isCallbackRunning() {
		return this._isCallbackRunning;
	}
  constructor(
  static from<OC extends CronOnCompleteCommand | null = null, C = null>(
  private _fnWrap(cmd: CronCommand<C, boolean>): CronCallback<C, boolean> {
  addCallback(callback: CronCallback<C, WithOnComplete<OC>>) {
		if (typeof callback === 'function') {
			this._callbacks.push(callback);
		}
	}
  setTime(time: CronTime) {
		if (!(time instanceof CronTime)) {
			throw new CronError('time must be an instance of CronTime.');
		}

		const wasRunning = this._isActive;
		this.stop();

		this.cronTime = time;
		if (time.realDate) this.runOnce = true;

		if (wasRunning) this.start();
	}
  nextDate() {
		return this.cronTime.sendAt();
	}
  async fireOnTick() {
  nextDates(i?: number) {
		return this.cronTime.sendAt(i ?? 0);
	}
  start() {
  lastDate() {
		return this.lastExecution;
	}
  private async _executeOnComplete() {
		if (typeof this.onComplete !== 'function') return;

		try {
			await this.onComplete.call(this.context);
		} catch (error) {
			console.error('[Cron] error in onComplete callback:', error);
		}
	}
  private async _waitForJobCompletion() {
		while (this._isCallbackRunning) {
			await new Promise(resolve => setTimeout(resolve, 100));
		}
	}
  stop() {
		if (this._timeout) clearTimeout(this._timeout);
		this._isActive = false;

		if (!this.waitForCompletion) {
			void this._executeOnComplete();
			return;
		}

		return Promise.resolve().then(async () => {
			await this._waitForJobCompletion();
			await this._executeOnComplete();
		});
	}
}
```

### eslint.config.mjs

```
// eslint.config.mjs

import eslintPluginPrettierRecommended from 'eslint-plugin-prettier/recommended';
import tseslint from 'typescript-eslint';
import globals from 'globals';
import tsParser from '@typescript-eslint/parser';
import jest from 'eslint-plugin-jest';
import js from '@eslint/js';
export default [
```

### examples/at_10_minutes.mjs

```
// examples/at_10_minutes.mjs

import { CronJob } from '../dist/index.js';
const job = new CronJob('* 10 * * * *', function () {
	const d = new Date();
	console.log('At Ten Minutes:', d);
});
```

### examples/at_midnight.mjs

```
// examples/at_midnight.mjs

import { CronJob } from '../dist/index.js';
const job = new CronJob('00 00 00 * * *', function () {
	const d = new Date();
	console.log('Midnight:', d);
});
```

### examples/basic.mjs

```
// examples/basic.mjs

import { CronJob } from '../dist/index.js';
const job = new CronJob('* * * * * *', function () {
	const d = new Date();
	console.log('Every second:', d);
});
```

### examples/complex_expr.mjs

```
// examples/complex_expr.mjs

import { CronJob } from '../dist/index.js';
const job = new CronJob('* 4-22 * * 1-5', function () {
	const d = new Date();
	console.log('Every Minute Between hours 4-22, Monday through Friday:', d);
});
```

### examples/every_10_minutes.mjs

```
// examples/every_10_minutes.mjs

import { CronJob } from '../dist/index.js';
const job = new CronJob('0 */10 * * * *', function () {
	const d = new Date();
	console.log('Every Tenth Minute:', d);
});
```

### examples/every_30_minutes_between_9_and_5.mjs

```
// examples/every_30_minutes_between_9_and_5.mjs

import { CronJob } from '../dist/index.js';
const job = new CronJob('0 */30 9-17 * * *', function () {
	const d = new Date();
	console.log('Every 30 minutes between 9-17:', d);
});
```

### examples/get_next_runs.mjs

```
// examples/get_next_runs.mjs

import { CronJob } from '../dist/index.js';
const job = new CronJob(
	'0 * * * * *',
	function () {
		console.log('Date: ', new Date());
	},
	null,
	true
);
const jobUTC = new CronJob(
	'0 * * * * *',
	function () {
		console.log('Date: ', new Date());
	},
	null,
	true,
	'UTC'
);
```

### examples/in_the_past.mjs

```
// examples/in_the_past.mjs

import { CronJob } from '../dist/index.js';
const d = new Date();
const job = new CronJob(
	d,
	() => {
		const d2 = new Date();
		console.log('Tick @:', d2);
	},
	() => {
		console.log('complete');
	}
);
```

### examples/is_crontime_valid.mjs

```
// examples/is_crontime_valid.mjs

import { validateCronExpression } from '../dist/index.js';
```

### examples/is_job_running.mjs

```
// examples/is_job_running.mjs

import { CronJob } from '../dist/index.js';
const job = new CronJob('* * * * * *', function () {
	const d = new Date();
	console.log('Every second:', d);
});
```

### examples/long_running_on_tick.mjs

```
// examples/long_running_on_tick.mjs

import { CronJob } from '../dist/index.js';
let isRunning = false;
const job = new CronJob('* * * * * *', function () {
	const d = new Date();
	console.log('Check every second:', d, ', isRunning: ', isRunning);

	if (!isRunning) {
		isRunning = true;

		setTimeout(function () {
			console.log('Long running onTick complete:', new Date());
			isRunning = false;
		}, 3000);
		console.log('setTimeout triggered:', new Date());
	}
});
```

### examples/mon_to_fri_at_11_30.mjs

```
// examples/mon_to_fri_at_11_30.mjs

import { CronJob } from '../dist/index.js';
const job = new CronJob('00 30 11 * * 1-5', function () {
	const d = new Date();
	console.log('onTick:', d);
});
```

### examples/multiple_jobs.mjs

```
// examples/multiple_jobs.mjs

import { CronJob } from '../dist/index.js';
const job = new CronJob('*/5 * * * * *', function () {
	const d = new Date();
	console.log('First:', d);
});
const job2 = new CronJob('*/8 * * * * *', function () {
	const d = new Date();
	console.log('Second:', d);
});
```

### examples/object_param.mjs

```
// examples/object_param.mjs

import { CronJob } from '../dist/index.js';
let isRunning = false;
const job = CronJob.from({ {...}
```

### examples/run_at_specific_date.mjs

```
// examples/run_at_specific_date.mjs

import { CronJob } from '../dist/index.js';
const date = new Date();
const job = new CronJob(date, function () {
	const d = new Date();
	console.log('Specific date:', date, ', onTick at:', d);
});
```

### examples/time_dom_syntax_with_tz.mjs

```
// examples/time_dom_syntax_with_tz.mjs

import { CronJob } from '../dist/index.js';
const job = new CronJob(
	'0 0 9 4 * *',
	function () {
		console.log('message');
	},
	null,
	true,
	'America/Sao_Paulo'
);
```

### examples/utc_offset_syntax.mjs

```
// examples/utc_offset_syntax.mjs

import { CronJob } from '../dist/index.js';
const job = new CronJob(
	'0 0 9 4 * *',
	function () {
		console.log('message');
	},
	null,
	true,
	null,
	null,
	null,
	-360 // UTC-6, represented in minutes
);
```

### src/errors.ts

```
// src/errors.ts

export class CronError {
}

export class ExclusiveParametersError {
  constructor(param1: string, param2: string) {
		super(`You can't specify both ${param1} and ${param2}`);
	}
}
```

### src/index.ts

```
// src/index.ts

import { DateTime } from 'luxon';
import { CronTime } from './time';
export const sendAt = (cronTime: string | Date | DateTime): DateTime =>
	new CronTime(cronTime).sendAt();
export const timeout = (cronTime: string | Date | DateTime): number =>
	new CronTime(cronTime).getTimeout();
export const validateCronExpression = CronTime.validateCronExpression;
```

### src/time.ts

```
// src/time.ts

import { DateTime, Zone } from 'luxon';
import {
	ALIASES,
	CONSTRAINTS,
	PARSE_DEFAULTS,
	PRESETS,
	RE_RANGE,
	RE_WILDCARDS,
	TIME_UNITS,
	TIME_UNITS_LEN,
	TIME_UNITS_MAP
} from './constants';
import { CronError, ExclusiveParametersError } from './errors';
import {
	CronJobParams,
	Ranges,
	TimeUnit,
	TimeUnitField
} from './types/cron.types';
type CustomZone = Zone & {
	zoneName?: string;
	fixed?: string;
};
type CustomDateTime = Omit<DateTime, 'zone'> & {
	zone: CustomZone;
};
export class CronTime {
  source: string | DateTime
  timeZone?: string
  utcOffset?: number
  realDate = false
  private second: TimeUnitField<'second'> = {}
  private minute: TimeUnitField<'minute'> = {}
  private hour: TimeUnitField<'hour'> = {}
  private dayOfMonth: TimeUnitField<'dayOfMonth'> = {}
  private month: TimeUnitField<'month'> = {}
  private dayOfWeek: TimeUnitField<'dayOfWeek'> = {}
  constructor(
  static validateCronExpression(cronExpression: string): {
  private _getWeekDay(date: DateTime) {
		return date.weekday === 7 ? 0 : date.weekday;
	}
  sendAt(i?: number): DateTime | DateTime[] {
  getTimeout() {
		return this.sendAt().toMillis() - DateTime.local().toMillis();
	}
  toString() {
		return this.toJSON().join(' ');
	}
  toJSON() {
		return TIME_UNITS.map(unit => {
			return this._wcOrAll(unit);
		});
	}
  getNextDateFrom(
  private _wcOrAll(unit: TimeUnit) {
		if (this._hasAll(unit)) {
			return '*';
		}

		const all = [];
		for (const time in this[unit]) {
			all.push(time);
		}

		return all.join(',');
	}
  private _hasAll(unit: TimeUnit) {
		const constraints = CONSTRAINTS[unit];
		const low = constraints[0];
		const high =
			unit === TIME_UNITS_MAP.DAY_OF_WEEK ? constraints[1] - 1 : constraints[1];

		for (let i = low, n = high; i < n; i++) {
			if (!(i in this[unit])) {
				return false;
			}
		}

		return true;
	}
  private _parse(source: string) {
  private _parseField(value: string, unit: TimeUnit) {
}
```

### src/utils.ts

```
// src/utils.ts

import { Ranges } from './types/cron.types';
export const getRecordKeys = <K extends Ranges[keyof Ranges]>(
	record: Partial<Record<K, boolean>>
) => {
	return Object.keys(record) as unknown as (keyof typeof record)[];
};
```

### src/types/cron.types.ts

```
// src/types/cron.types.ts

import { SpawnOptions } from 'child_process';
import { DateTime } from 'luxon';
import { CONSTRAINTS, TIME_UNITS_MAP } from '../constants';
import { CronJob } from '../job';
import { IntRange } from './utils';
interface BaseCronJobParams<
	OC extends CronOnCompleteCommand | null = null,
	C = null
> {
	cronTime: string | Date | DateTime;
	onTick: CronCommand<C, WithOnComplete<OC>>;
	onComplete?: OC;
	start?: boolean | null;
	context?: C;
	runOnInit?: boolean | null;
	unrefTimeout?: boolean | null;
	waitForCompletion?: boolean | null;
	errorHandler?: ((error: unknown) => void) | null;
	threshold?: number | null;
	name?: string | null;
}
type CronJobParams<
	OC extends CronOnCompleteCommand | null = null,
	C = null
> = BaseCronJobParams<OC, C> &
	(
		| {
				timeZone?: string | null;
				utcOffset?: never;
		  }
		| {
				timeZone?: never;
				utcOffset?: number | null;
		  }
	);
type CronContext<C> = C extends null ? CronJob : NonNullable<C>;
type CronCallback<C, WithOnCompleteBool extends boolean = false> = (
	this: CronContext<C>,
	onComplete: WithOnCompleteBool extends true ? CronOnCompleteCallback : never
) => void | Promise<void>;
type CronOnCompleteCallback = () => void | Promise<void>;
type CronSystemCommand =
	| string
	| {
			command: string;
			args?: readonly string[] | null;
			options?: SpawnOptions | null;
	  };
type CronCommand<C, WithOnCompleteBool extends boolean = false> =
	| CronCallback<C, WithOnCompleteBool>
	| CronSystemCommand;
type CronOnCompleteCommand = CronOnCompleteCallback | CronSystemCommand;
type WithOnComplete<OC> = OC extends null ? false : true;
type TimeUnit = (typeof TIME_UNITS_MAP)[keyof typeof TIME_UNITS_MAP];
type TimeUnitField<T extends TimeUnit> = Partial<
	Record<Ranges[T], boolean>
>;
interface Ranges {
	second: SecondRange;
	minute: MinuteRange;
	hour: HourRange;
	dayOfMonth: DayOfMonthRange;
	month: MonthRange;
	dayOfWeek: DayOfWeekRange;
}
type SecondRange = IntRange<
	(typeof CONSTRAINTS)['second'][0],
	(typeof CONSTRAINTS)['second'][1]
>;
type MinuteRange = IntRange<
	(typeof CONSTRAINTS)['minute'][0],
	(typeof CONSTRAINTS)['minute'][1]
>;
type HourRange = IntRange<
	(typeof CONSTRAINTS)['hour'][0],
	(typeof CONSTRAINTS)['hour'][1]
>;
type DayOfMonthRange = IntRange<
	(typeof CONSTRAINTS)['dayOfMonth'][0],
	(typeof CONSTRAINTS)['dayOfMonth'][1]
>;
type MonthRange = IntRange<
	(typeof CONSTRAINTS)['month'][0],
	(typeof CONSTRAINTS)['month'][1]
>;
type DayOfWeekRange = IntRange<
	(typeof CONSTRAINTS)['dayOfWeek'][0],
	(typeof CONSTRAINTS)['dayOfWeek'][1]
>;
```

### src/types/utils.ts

```
// src/types/utils.ts

type IntRange<F extends number, T extends number> = Exclude<
	Enumerate<T>,
	Enumerate<F, false>
>;
type Enumerate<
	N extends number,
	WithTail extends boolean = true,
	Acc extends number[] = []
> = Acc['length'] extends N
	? WithTail extends true
		? [...Acc, Acc['length']][number]
		: Acc[number]
	: Enumerate<N, WithTail, [...Acc, Acc['length']]>;
```

## Test Coverage Summary

### tests/cron.fuzz.ts

```
# tests/cron.fuzz.ts
(no test names found)
```

### tests/cron.test.ts

```
# tests/cron.test.ts
- cron
- should not stop job if sendAt takes time to complete (#962)
- with seconds
- should run every second (* * * * * *)
- should run second with onComplete (* * * * * *)
- should use standard cron no-seconds syntax (* * * * *)
- should run every second for 5 seconds (* * * * * *)
- should run every second for 5 seconds with onComplete (* * * * * *)
- should run every second for 5 seconds (*/1 * * * * *)
- should run every 2 seconds for 1 seconds (*/2 * * * * *)
- should run every 2 seconds for 5 seconds (*/2 * * * * *)
- should run every second for 5 seconds with onComplete (*/1 * * * * *)
- should run every second for a range ([start]-[end] * * * * *)
- should run every second for a range ([start]-[end] * * * * *) with onComplete
- should default to full range when upper range not provided (1/2 * * * * *)
- should run every second (* * * * * *) using the object constructor
- should run every second with onComplete (* * * * * *) using the object constructor
- with minutes
- should fire every 60 min
- should run every 45 minutes for 2 hours (0 */45 * * * *)
- should run every 45 minutes for 2 hours (0 */45 * * * *) with onComplete
- should start and stop job from outside
- should start and stop job from inside (default context)
- with date
- should run on a specific date
- should run on a specific date and call onComplete from onTick
- should run on a specific date and call onComplete from onTick using the object constructor
- should not be able to call onComplete from onTick if if wasn
- should wait and not fire immediately
- should wait but fire on init
- should fire on init but not run until started
- with timezone
- should run a job using cron syntax with a timezone
- should run a job using cron syntax with a 
- should run a job using a date
- should use system timezone by default (issue #971)
- should test if timezone is valid.
- onTick scoping
- should scope onTick to running job
- should scope onTick to running job using the object constructor
- should scope onTick to object
- should scope onTick to object using the object constructor
- should not get into an infinite loop on invalid times
- should not get into an infinite loop when using uncommon offsets
- should not throw if at least one time is valid
- should test start of month
- should not fire if time was adjusted back
- should run every day at 3:59:59
- should run every 2 hours between hours
- should run every minute
- should run every day at 12:30
- should trigger onTick at midnight
- should run every day UTC
- should run once not double
- should work correctly for max match interval
- with utcOffset
- should run a job using cron syntax with number format utcOffset
- should run a job using cron syntax with numeric format utcOffset with minute support
- should run a job using cron syntax with number format utcOffset that is 0
- should be able to detect out of range days of month
- setTime
- should start, change time, start again
- should start, stop, change time, not start again
- should setTime with invalid object
- should start, change time, exception
- should create recurring job, setTime with actual date, start and run once (#739)
- nextDate(s)
- should give the next date to run at
- should give the next 5 dates to run at
- should give an empty array when called without argument
- should automatically setup a new timeout if we roll past the max timeout delay
- should give the correct last execution date
- should give the correct last execution date for intervals greater than 25 days (#710)
- should throw when providing both exclusive parameters timeZone and utcOffset
- should throw when providing both exclusive parameters timeZone and utcOffset using the object constructor
- should support async callback
- should catch errors every time, if errorHandler is provided
- should catch errors in async onTick, if errorHandler is provided
- should log errors if errorHandler is NOT provided
- waitForCompletion and job status tracking
- should wait for async job completion when waitForCompletion is true
- should not wait for job completion when waitForCompletion is false
- should track multiple running jobs correctly
- should handle stop() correctly while job is running
- Daylight Saving Time
- should not get into an infinite loop on Lisbon DST forward jump
- should not get into an infinite loop on Paris DST forward jump
- should still execute at the desired interval when the time changes back one hour
```

### tests/crontime.test.ts

```
# tests/crontime.test.ts
- crontime
- should test stars (* * * * * *)
- should test digit (0 * * * * *)
- should test multi digits (08 * * * * *)
- should test all digits (08 8 8 8 8 5)
- should test too many digits (08 8 8 8 8 5)
- should test standard cron format (* * * * *)
- should test standard cron format (8 8 8 8 5)
- should test hyphen (0-10 * * * * *)
- should test multi hyphens (0-10 0-10 * * * *)
- should test all hyphens (0-10 0-10 1-10 1-10 1-7 0-1)
- should accept all valid ranges (0-59 0-59 0-23 1-31 1-12 0-7)
- should test comma (0,10 * * * * *)
- should test multi commas (0,10 0,10 * * * *)
- should test all commas (0,10 0,10 1,10 1,10 1,7 0,1)
- should test alias (* * * * jan *)
- should test multi aliases (* * * * jan,feb *)
- should test all aliases (* * * * jan,feb mon,tue)
- should test unknown alias (* * * * jar *)
- should test unknown alias - short (* * * * j *)
- should be case-insensitive for aliases (* * * * JAN,FEB MON,TUE)
- should test too few fields
- should test too many fields
- should return the same object with 0 & 7 as Sunday (except 
- should test out of range values
- should test out of range minute
- should test out of range hour
- should test out of range day-of-month
- should test out of range month
- should test out of range day-of-week
- should test invalid wildcard expression
- should test invalid step
- should test invalid range
- should test Date
- should test day roll-over
- should test illegal repetition syntax
- should test next date
- should throw an exception because next date is invalid
- should test next real date
- presets
- should parse @secondly
- should parse @minutely
- should parse @hourly
- should parse @daily
- should parse @weekly
- should parse @weekdays
- should parse @weekends
- should parse @monthly
- should parse @yearly
- should throw an exception because 
- (* * * L * *)
- (* * * * * L)
- should strip off millisecond
- should strip off millisecond (2)
- should expose getNextDateFrom as a public function
- should generate the right next days when cron is set to every minute
- should generate the right next days when cron is set to every 15 min
- should work around offset changes that shift time back (1)
- should work around offset changes that shift time back (2)
- should work around offset changes that shifts time forward
- should not execute immediately if conditions have not been met during forward DST jump
- Should schedule jobs inside offset changes when started exactly one month before, for monthly jobs
- Should schedule jobs inside offset changes that shifts time forward to the end of the shift, for weekly jobs
- Should schedule jobs inside offset changes that shifts the time forward to the end of the shift, for daily jobs
- Should schedule jobs inside offset changes that shifts the time forward to the end of the shift, for hourly jobs
- Should schedule jobs inside offset changes that shifts the time forward to the end of the shift, for minutely jobs
- should generate the right N next days for * * * * *
- should generate the right  N next days for 0 0 9 * * *
- should generate the right  N next days for 0 0 * * * with a time zone
- should generate the right  N next days for */3 * * * * with a time zone
- should test valid range of months (*/15 * * 7-12 *)
- should generate the right next day when cron is set to every 15 min in Feb
- should generate the right next day when cron is set to both day of the month and day of the week (1)
- should generate the right next day when cron is set to both day of the month and day of the week (2)
- should generate the right next day when cron is set to both day of the month and day of the week (3)
- should accept 0 as a valid UTC offset
- should accept -120 as a valid UTC offset
- should detect real date in the past
- should throw when providing both exclusive parameters timeZone and utcOffset
- validateCronExpression
- should return true for valid cron expressions
- should return false for invalid cron expressions
```

### tests/threshold.test.ts

```
# tests/threshold.test.ts
- threshold behavior
- should call the callback the correct amount of times
- should execute job immediately on start if negative timeout is within threshold
- should execute job immediately if negative timeout is within threshold
- should skip immediate execution if negative timeout exceeds threshold
- should use 250ms as default threshold
- should properly identify named jobs in logs
- should properly identify unnamed jobs in logs
```

## Documentation Outline

### .github/PULL_REQUEST_TEMPLATE.md

```
# .github/PULL_REQUEST_TEMPLATE.md
## Description
  <!--- Describe your changes in detail -->
## Related Issue
  <!--- This project only accepts pull requests related to open issues -->
## Motivation and Context
  <!--- Why is this change required? What problem does it solve? -->
## How Has This Been Tested?
  <!--- Please describe in detail how you tested your changes
## Screenshots (if appropriate):
## Types of changes
  <!--- What types of changes does your code introduce? Put an `x` in all the boxes that apply: -->
## Checklist:
  <!--- Go over all the following points, and put an `x` in all the boxes that apply
```


---
*Generated by [git-context](https://github.com/YOUR_USERNAME/git-context) v0.1.0*

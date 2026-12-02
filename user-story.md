# User Story Template

Every story on the Kanban board of this project uses the template below.
Copy it into a new GitHub issue, fill the three placeholders, then add the
acceptance criteria in Gherkin (Given / When / Then).

## Story

> **As a** `<role>`
> **I need** `<function>`
> **So that** `<benefit>`

## Acceptance criteria

```gherkin
Given <some initial context>
When <an action is taken>
Then <the expected outcome is observed>
```

## Definition of Done

- [ ] Code implemented and linted with `flake8`
- [ ] Unit tests written and green with `nosetests`
- [ ] The CI workflow (`ci-build.yaml`) is green on `main`
- [ ] The story is moved to the **Done** column of the Kanban board

## Example

> **As a** storefront developer
> **I need** to create a counter through `POST /counters/<name>`
> **So that** the hit counter of a new page can start at zero

```gherkin
Given the counter service is running
When I POST a new counter name
Then I receive 201 Created with the counter set to 0
And the Location header points to the new counter
```

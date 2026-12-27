-- Schema 9 (M2B step A, part 2, the owner's closure change): the part of `share` that came from a
-- workplace that closed, since the last review. The next one may open the posts for it at once.
ALTER TABLE workplace_need ADD COLUMN taken_over INTEGER NOT NULL DEFAULT 0
  CHECK (taken_over >= 0)

# 000 Execution validation

## Request
Before working on the LLM-generated tests, rerun the canary test execution, so that a test
failure is never caused by the engineering (Docker image, transplant location, build
command) rather than by the test or the breaking change.

## Motivation
A test transplanted into the wrong place, or built the wrong way, fails for reasons that
have nothing to do with the breaking change. In the earlier pipeline the PRE and BREAKING
transplants disagree for some instances (see spec 001). The execution setup has to be shown
to work on each instance before its LLM results can be trusted.

## Scope
Two steps, run in order. Each step is checked properly before moving on.

1. **BUMP's own failing tests.** For every BUMP instance, run the test that BUMP reports as
   failing after the update, in the instance's Docker images, once, with a 10-minute limit.
   Only the instances whose test runs within 10 minutes are **selected**; the rest are
   recorded with the reason and left out. For the selected ones, on PRE the test should pass
   and on BREAKING it should fail.
   In the same pass, for every instance:
   - **Extract the Java version** used by the project (from the Docker image and the
     project's build configuration). It is passed to the LLM in the prompt (spec 003).
   - **Verify the test runner** (JUnit 4, JUnit 5, TestNG, ...) recorded in
     `updated_FinalBUMP_Instances_with_TestRunner.csv`. Fill in missing values and fix
     wrongly categorised ones, checked against the project's dependencies and its real tests.
2. **Canary test.** For every instance, transplant the canary test (a single `@Test` that
   prints `Hello World`) into the
   location the pipeline will use (project root, module, test root, package), then compile
   and run it on PRE and on BREAKING. It should pass on both. This checks the transplant
   location and build command by themselves.

- **Every failure is checked by hand** and its cause fixed, or recorded if it can't be fixed.
- For multi-module instances, this is where the correct module is found: the module is
  correct when the canary test compiles and runs there. It is recorded in the transplant
  config file from spec 001.
- The instances that pass both steps form the **validated sample**. All later specs work on
  this sample.

## Output
- Per instance: result of step 1 and step 2 on PRE and BREAKING, the transplant used, the
  Java version, the verified test runner, and for each failure the cause found by hand and
  what was done about it.
- A corrected instance file, with the Java version and verified test runner added. The
  original CSV is kept unchanged.
- The validated sample list, and the transplant config file.

## Builds on
- `canaryTest/transplantCanary.py` and `canaryTest/transplantActualOnCanary.py` from the
  earlier experiment. They are not changed; the new version goes in `BreakGuard-Major/`.

## Decisions
- 2026-12-17: The canary test is a single `@Test` method that prints `Hello World`. It only
  checks that the transplant is correct: the test is found, compiled and run at that location.

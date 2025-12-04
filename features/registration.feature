Feature: User registration validation
  Registration must validate age and phone number.

  Background:
    Given a registration validator

  Scenario: Successful registration for adult user with valid phone
    Given user birth date is "2000-01-01"
    And user phone number is "8 (999) 123-44-55"
    When I validate age
    And I clean the phone
    Then age check result should be "True"
    And cleaned phone should be "+79991234455"

  Scenario: Boundary age - user turns 18 today
    Given user birth date is exactly 18 years ago from today
    And user phone number is "8 (999) 123-44-55"
    When I validate age
    Then age check result should be "True"

  Scenario: Invalid foreign or malformed phone number
    Given user birth date is "2000-01-01"
    And user phone number is "+1 (202) 555-0199"
    When I try to clean the phone
    Then a phone validation error should be raised

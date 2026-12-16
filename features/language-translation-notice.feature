Feature: Localized content uses the same header as the English edition
  Translation is not an extra disclaimer in the page header. The language switcher and
  structured language links still identify the available editions.

  Background:
    Given the language case is projected

  Scenario Outline: Previously published translations are rendered without a notice
    When I open the language page "<route>"
    Then the page has no translation line
    And the HTML still reports language "<language>" and the original path "<original>"

    Examples:
      | route                                                | language | original                                      |
      | /es/field-notes/0b7fb74e/dirigir-una-historia/          | es-419   | /field-notes/0b7fb74e/steer-a-story/            |
      | /zh/field-notes/0b7fb74e/如何引导一篇报道/               | zh-Hans  | /field-notes/0b7fb74e/steer-a-story/            |
      | /es/conceptos/evaluaciones-de-agentes/                | es-419   | /wiki/agent-evals/                             |

  Scenario: The existing Spanish translation of a post shows no notice
    Given the language case is projected with a translated post
    When I open the language page "/es/publicaciones/83b091d7/nota-de-juegos/"
    Then the page has no translation line
    And the HTML still reports language "es-419" and the original path "/posts/83b091d7/synthetic-gaming-post-3/"

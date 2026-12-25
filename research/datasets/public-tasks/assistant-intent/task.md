---
domain: 'Requests to a voice assistant (MASSIVE, English)'
pipeline_purpose: 'Sort a request by what the user wants done.'
data_characteristics: 'One short spoken-style request in English, in lower case. The gold is one of about 60
  intents, each named by its area and the action wanted.'
optimization_goals: 'Maximize exact match of the label.'
key_challenges: 'Many intents share an area and differ only in the action, and a request is a few words long.'
upstream_context: ''
downstream_context: ''
---
# What a user asks an assistant for

Which of 59 intents a request to a voice assistant carries, on the English part of MASSIVE (FitzGerald et al. 2022).

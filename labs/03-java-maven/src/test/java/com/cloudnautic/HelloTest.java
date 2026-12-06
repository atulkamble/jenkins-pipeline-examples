package com.cloudnautic;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertEquals;

class HelloTest {
    @Test
    void greetsTheLearner() {
        assertEquals("Hello, Jenkins!", Hello.greet("Jenkins"));
    }
}

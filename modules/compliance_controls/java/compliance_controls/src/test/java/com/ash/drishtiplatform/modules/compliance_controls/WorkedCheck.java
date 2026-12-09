/*
 * Project Drishti · Any data. Any domain. One grammar.
 *
 * Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
 * All rights reserved.
 *
 * PROPRIETARY AND CONFIDENTIAL.
 *
 * See the LICENSE file in the root of this repository for the full terms.
 */
package com.ash.drishtiplatform.modules.compliance_controls;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.within;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider.Provided;
import java.util.ArrayList;
import java.util.List;

/** Test helper: calls a provider's function by name and evaluates the worked examples of the module's docs. */
final class WorkedCheck {

    private WorkedCheck() {
    }

    /** The function of that name; fails when the provider has none. */
    static Provided function(FunctionProvider p, String name) {
        return p.functions().stream().filter(f -> f.name().equals(name)).findFirst()
            .orElseThrow(() -> new AssertionError("no function " + name));
    }

    /** Calls the function with the arguments. */
    static Object call(FunctionProvider p, String name, Object... args) {
        List<Object> list = new ArrayList<>();
        for (Object a : args) {
            list.add(a);
        }
        return function(p, name).body().apply(list);
    }

    /** Equal for texts and booleans, within 1e-9 for numbers, element by element for lists; null equals null only. */
    static void same(Object expected, Object actual, String what) {
        if (expected == null) {
            assertThat(actual).as(what).isNull();
        } else if (expected instanceof Number n) {
            assertThat(actual).as(what).isInstanceOf(Number.class);
            assertThat(((Number) actual).doubleValue()).as(what).isCloseTo(n.doubleValue(), within(1e-9));
        } else if (expected instanceof List<?> l) {
            assertThat(actual).as(what).isInstanceOf(List.class);
            List<?> got = (List<?>) actual;
            assertThat(got).as(what + " size").hasSize(l.size());
            for (int i = 0; i < l.size(); i++) {
                same(l.get(i), got.get(i), what + "[" + i + "]");
            }
        } else {
            assertThat(actual).as(what).isEqualTo(expected);
        }
    }

    /** Evaluates one worked example line. */
    static void check(FunctionProvider p, String line) {
        int eq = line.lastIndexOf(") = ");
        String call = line.substring(0, eq + 1);
        Object expected = value(line.substring(eq + 4).trim());
        String name = call.substring(0, call.indexOf('('));
        List<Object> args = list("[" + call.substring(call.indexOf('(') + 1, call.length() - 1) + "]");
        same(expected, function(p, name).body().apply(args), line);
    }

    private static Object value(String s) {
        s = s.trim();
        if (s.equals("null")) {
            return null;
        }
        if (s.equals("true") || s.equals("false")) {
            return Boolean.valueOf(s);
        }
        if (s.startsWith("'")) {
            return s.substring(1, s.length() - 1);
        }
        if (s.startsWith("[")) {
            return list(s);
        }
        return Double.valueOf(s);
    }

    private static List<Object> list(String s) {
        String inner = s.substring(1, s.length() - 1);
        List<Object> out = new ArrayList<>();
        int depth = 0;
        boolean quoted = false;
        StringBuilder cur = new StringBuilder();
        for (char c : inner.toCharArray()) {
            if (c == '\'') {
                quoted = !quoted;
            }
            if (!quoted && c == '[') {
                depth++;
            }
            if (!quoted && c == ']') {
                depth--;
            }
            if (!quoted && depth == 0 && c == ',') {
                out.add(value(cur.toString()));
                cur.setLength(0);
            } else {
                cur.append(c);
            }
        }
        if (!cur.toString().isBlank()) {
            out.add(value(cur.toString()));
        }
        return out;
    }
}

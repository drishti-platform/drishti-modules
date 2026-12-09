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
package com.ash.drishtiplatform.modules.hospital_operations;

import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.time.ZonedDateTime;
import java.time.temporal.ChronoUnit;
import java.util.Date;

/**
 * Null-safe arithmetic and date helpers of the module's functions. Every helper returns null, never throws, when an argument is missing
 * or is not what it should be (not a number, not a date) or when a result is undefined (a zero denominator, not a finite number).
 * Timestamps without an offset are read as UTC.
 */
final class Figures {

    private Figures() {
    }

    /** A number from an argument, or null when it is missing, not a number or not finite. */
    static Double num(Object o) {
        if (o instanceof Number n) {
            return fin(n.doubleValue());
        }
        if (o == null) {
            return null;
        }
        try {
            return fin(Double.parseDouble(String.valueOf(o).trim()));
        } catch (NumberFormatException e) {
            return null;
        }
    }

    /** The value when it is a finite number, else null. */
    static Double fin(double d) {
        return Double.isNaN(d) || Double.isInfinite(d) ? null : d;
    }

    /** {@code a / b}; null when either is missing or b is zero. */
    static Double ratio(Double a, Double b) {
        return a == null || b == null || b == 0.0 ? null : fin(a / b);
    }

    /** {@code a - b}; null when either is missing. */
    static Double minus(Double a, Double b) {
        return a == null || b == null ? null : fin(a - b);
    }

    /** {@code a * b}; null when either is missing. */
    static Double times(Double a, Double b) {
        return a == null || b == null ? null : fin(a * b);
    }

    /** {@code a * k}; null when a is missing. */
    static Double scale(Double a, double k) {
        return a == null ? null : fin(a * k);
    }

    /** The value, or 0 when it is negative; null when missing. */
    static Double floorZero(Double a) {
        return a == null ? null : Math.max(0.0, a);
    }

    /** The argument as text, or null when it is missing. */
    static String text(Object o) {
        return o == null ? null : String.valueOf(o);
    }

    /** A calendar date from a date, a timestamp or an ISO text (date or date and time); null when it is none of these. */
    static LocalDate date(Object o) {
        if (o instanceof LocalDate d) {
            return d;
        }
        if (o instanceof LocalDateTime t) {
            return t.toLocalDate();
        }
        if (o instanceof OffsetDateTime t) {
            return t.toLocalDate();
        }
        if (o instanceof ZonedDateTime t) {
            return t.toLocalDate();
        }
        if (o instanceof Instant i) {
            return i.atOffset(ZoneOffset.UTC).toLocalDate();
        }
        if (o instanceof Date d) {
            return d.toInstant().atOffset(ZoneOffset.UTC).toLocalDate();
        }
        if (o == null) {
            return null;
        }
        String s = String.valueOf(o).trim();
        if (s.length() < 10) {
            return null;
        }
        try {
            return LocalDate.parse(s.substring(0, 10));
        } catch (RuntimeException e) {
            return null;
        }
    }

    /** Whole days from one date to another ({@code to - from}); null when either is missing or not a date. */
    static Long days(Object from, Object to) {
        LocalDate a = date(from);
        LocalDate b = date(to);
        return a == null || b == null ? null : ChronoUnit.DAYS.between(a, b);
    }

    /** A moment from a timestamp or an ISO text (with or without an offset, or a bare date); null when it is none of these. */
    static Instant instant(Object o) {
        if (o instanceof Instant i) {
            return i;
        }
        if (o instanceof OffsetDateTime t) {
            return t.toInstant();
        }
        if (o instanceof ZonedDateTime t) {
            return t.toInstant();
        }
        if (o instanceof LocalDateTime t) {
            return t.toInstant(ZoneOffset.UTC);
        }
        if (o instanceof LocalDate d) {
            return d.atStartOfDay().toInstant(ZoneOffset.UTC);
        }
        if (o instanceof Date d) {
            return d.toInstant();
        }
        if (o == null) {
            return null;
        }
        String s = String.valueOf(o).trim().replace(' ', 'T');
        try {
            return OffsetDateTime.parse(s).toInstant();
        } catch (RuntimeException e) {
            // no offset: read as UTC below
        }
        try {
            return LocalDateTime.parse(s).toInstant(ZoneOffset.UTC);
        } catch (RuntimeException e) {
            // a bare date: below
        }
        try {
            return LocalDate.parse(s).atStartOfDay().toInstant(ZoneOffset.UTC);
        } catch (RuntimeException e) {
            return null;
        }
    }

    /** Minutes from one moment to another ({@code to - from}); null when either is missing or not a timestamp. */
    static Double minutes(Object from, Object to) {
        Instant a = instant(from);
        Instant b = instant(to);
        return a == null || b == null ? null : Duration.between(a, b).toMillis() / 60000.0;
    }
}

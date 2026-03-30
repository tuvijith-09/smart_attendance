package com.smartattendance.repository;

import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;

import com.smartattendance.entity.Student;

public interface StudentRepository extends JpaRepository<Student, Integer> {

    Optional<Student> findByPRN(String PRN);
}